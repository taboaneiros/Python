# ap_monitor/ssh_client.py

import paramiko
import time

def get_connected_clients(host, username, password):
    """
    Conecta via SSH, abre um shell, executa o comando,
    lida com a paginação e retorna uma lista de dicionários com dados dos clientes.
    """
    client = paramiko.SSHClient()
    all_output = ""
    try:
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        client.connect(hostname=host, username=username, password=password, timeout=20)

        shell = client.invoke_shell()

        time.sleep(1)
        shell.recv(65535).decode('utf-8')

        command = 'show station\n'
        shell.send(command)

        while True:
            time.sleep(1)
            output = shell.recv(65535).decode('utf-8')
            all_output += output

            if "--More--" in output:
                shell.send(' ')

            if '#' in output or '>' in output:
                break

        shell.close()

        # Remove o prompt de paginação da string antes de processar as linhas
        all_output = all_output.replace('--More--', '')

        print("--- DEBUG: SAÍDA COMPLETA DO COMANDO (Após remoção do prompt de paginação) ---")
        print(all_output)
        print("--- FIM DO DEBUG ---")

        lines = all_output.strip().split('\n')

        client_data_lines = []
        is_data_section = False
        for line in lines:
            if line.startswith('--------------'):
                is_data_section = True
                continue

            if is_data_section and 'AH' not in line and line.strip():
                client_data_lines.append(line.strip())

        clients = []
        for line in client_data_lines:
            parts = line.split()

            if len(parts) >= 12:
                client_dict = {
                    'mac_addr': parts[0],
                    'ip_addr': parts[1],
                    'chan': parts[2],
                    'tx_rate': parts[3],
                    'rx_rate': parts[4],
                    'power': parts[5].replace('(', ' ('),
                    'a_mode': parts[6],
                    'cipher': parts[7] + ' ' + parts[8],
                    'a_time': parts[9],
                    'state': parts[-1]
                }
                clients.append(client_dict)

        return clients

    except paramiko.AuthenticationException:
        return {'error': "Erro de autenticação: Credenciais de acesso ao AP incorretas."}
    except Exception as e:
        return {'error': f"Erro ao conectar ou executar comando SSH: {e}"}
    finally:
        if client:
            client.close()