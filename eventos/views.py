from django.shortcuts import render, redirect
from django.contrib.messages import constants
from django.contrib import messages
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.conf import settings
from .models import Usuario
from datetime import datetime
from dateutil.relativedelta import relativedelta
from PIL import Image, ImageFont, ImageDraw
from celery import shared_task
from enums.enum_meses import Meses


def inscricao(request) -> render:
    """Renderiza a página de inscrição.

    Args:
        request (Any): Requisição feita pelo usuário.

    Returns:
        render: Renderizador da página HTML.
    """
    return render(request, 'inscricao.html')


def valida_inscricao(request) -> render | redirect:
    """Realiza as seguintes validações:
        * se os dados do usuário estão corretos;
        * se o usuário já está cadastrado no evento;

    Args:
        request (Any): Requisição feita pelo usuário.

    Returns:
        render | redirect: Renderiza ou Redireciona para a página HTML. 
    """
    nome = request.POST.get('nome')
    email = request.POST.get('email')

    if len(nome.strip()) < 1 or len(email.strip()) < 1:
        messages.add_message(request, constants.ERROR,
                             'Nome e E-mail são obrigatórios.')
        return redirect('/eventos/inscricao')
    else:
        usuario = Usuario(
            email=email,
            nome=nome
        )
        if len(Usuario.objects.filter(email=email)) > 0:
            messages.add_message(request, constants.WARNING,
                                 'Este E-mail já está cadastrado no evento.')
            return redirect('/eventos/inscricao')
        else:
            usuario.save()
            envia_email.delay(usuario.id)
            return render(request, 'obrigado.html', {'primeiro_nome': usuario.nome.split(' ')[0]})


def obrigado(request) -> render | redirect:
    """Renderiza a página de obrigado

    Args:
        request (Any): Requisição feita pelo usuário.

    Returns:
        render | redirect: Renderiza ou Redireciona para a página HTML. 
    """
    if request.method == 'POST':
        return render(request, 'obrigado.html')
    else:
        return redirect('/eventos/inscricao')


@shared_task()
def envia_email(id_usuario: int):
    """Envia o E-mail de confirmação da inscrição ao evento, contendo:
        * As principais informações sobre o evento;
        * Ingresso gerado para o evento; 

    Args:
        id_usuario (int): Id do usuário a ser enviado o E-mail.
    """
    data_evento = gerar_data_evento()
    usuario = Usuario.objects.get(id=id_usuario)
    gerar_ingresso_evento(usuario.id, data_evento)
    html_content = render_to_string(
        'email_ingresso_confirmado.html', {
            'primeiro_nome': usuario.nome.split(' ')[0],
            'data_evento':  data_evento,
        },
    )
    text_content = strip_tags(html_content)

    email = EmailMultiAlternatives(
        'Seu Ingresso Chegou!',
        text_content,
        settings.DEFAULT_FROM_EMAIL,
        [usuario.email]
    )

    email.attach_alternative(html_content, 'text/html')
    with open(f'media/ingressos/ingresso_00{usuario.id}.png', 'rb') as ingresso:
        email.attach('ingresso.png', ingresso.read(), 'image/png')
    email.send()


def gerar_data_evento() -> dict:
    """Gera uma data futura para a realização do evento. 

    Returns:
        dict: Dicionário com a data gerada.
    """
    data = datetime.today() + relativedelta(weeks=2)
    return {'dia': data.day, 'mes': list(Meses)[data.month - 1].value, 'ano': data.year}


def gerar_ingresso_evento(id_usuario: int, data_evento: dict):
    """Gera e salva uma imagem do ingresso no diretório 'media/ingressos/'.

    Args:
        id_usuario (int): Id do usuário a ser gerado o ingresso.
        data_evento (dict): Data da realização do evento.
    """
    usuario = Usuario.objects.get(id=id_usuario)

    coord_nome = (470, 435)
    coord_data = (1016, 180)

    dict_coords = {
        1: (1360, 160),  # Para IDs de 0 a 9
        2: (1360, 95)    # Para IDs de 10 a 99
    }
    coord_numero = dict_coords.get(len(str(usuario.id)), (1360, 30))

    imagem = Image.open('templates/static/images/ingresso.png')
    desenho = ImageDraw.Draw(imagem)

    fonte = ImageFont.truetype('fonts/OpenSans-Semibold.ttf', 64)
    nome = usuario.nome.split(' ')
    desenho.text(
        coord_nome,
        f'{nome[0]} {nome[-1] if len(nome) > 1 else ''}',
        font=fonte,
        fill=(255, 255, 255),
    )

    fonte = ImageFont.truetype('fonts/OpenSans-Bold.ttf', 120)

    bbox = desenho.textbbox((0, 0), f'{usuario.id}', font=fonte)
    w = (bbox[2] - bbox[0]) + 42
    h = (bbox[3] - bbox[1]) + 42

    img_texto = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    desenho_texto = ImageDraw.Draw(img_texto)

    desenho_texto.text(
        (0, 0),
        f'{usuario.id}',
        font=fonte,
        fill=(0, 0, 0),
    )

    imagem.paste(img_texto.rotate(
        90, expand=True),
        coord_numero,
        img_texto.rotate(90, expand=True)
    )

    fonte = ImageFont.truetype('fonts/OpenSans-Semibold.ttf', 28)
    desenho.text(
        coord_data,
        f'{data_evento['dia']} {data_evento['mes']} de {data_evento['ano']}',
        font=fonte,
        fill=(255, 255, 255),
    )

    imagem.save(
        f'{settings.MEDIA_ROOT}/ingressos/ingresso_00{usuario.id}.png'
    )
