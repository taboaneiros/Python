# ap_monitor/views.py

from django.shortcuts import render
from django.conf import settings
from .ssh_client import get_connected_clients

def client_list(request):
    """
    View que obtém a lista de clientes e a exibe em um formato de tabela.
    """
    ap_host = settings.AP_HOST
    ap_user = settings.AP_USER
    ap_pass = settings.AP_PASS

    # A função agora retorna uma lista de dicionários ou um dicionário de erro
    client_data = get_connected_clients(ap_host, ap_user, ap_pass)

    if isinstance(client_data, dict) and 'error' in client_data:
        context = {
            'error_message': client_data['error'],
            'clients': None
        }
    else:
        context = {
            'clients': client_data,
            'error_message': None
        }

    return render(request, 'ap_monitor/client_list.html', context)