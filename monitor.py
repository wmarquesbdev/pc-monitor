# monitora CPU, RAM, disco e rede do PC em tempo real

import psutil
import platform
import time
import os
from datetime import datetime
from config import LIMITE_CPU, LIMITE_RAM, LIMITE_DISCO, INTERVALO, CICLOS


def limpar_tela():
    """limpa o terminal pra dar aquele efeito de atualização"""
    os.system("cls" if os.name == "nt" else "clear")


def pegar_info_sistema():
    """pega as infos basicas do sistema operacional"""
    info = {
        "so": platform.system(),
        "versao": platform.version(),
        "maquina": platform.node(),
        "processador": platform.processor() or "N/A",
    }
    return info


def pegar_uso_cpu():
    """retorna o uso da CPU em porcentagem"""
    # interval=1 faz ele medir durante 1 segundo pra dar um valor mais preciso
    return psutil.cpu_percent(interval=1)


def pegar_uso_ram():
    """retorna dados da memoria RAM"""
    ram = psutil.virtual_memory()
    return {
        "total_gb": round(ram.total / (1024 ** 3), 1),
        "usada_gb": round(ram.used / (1024 ** 3), 1),
        "porcentagem": ram.percent,
    }


def pegar_uso_disco():
    """retorna dados do disco principal (C:)"""
    disco = psutil.disk_usage("/")
    return {
        "total_gb": round(disco.total / (1024 ** 3), 1),
        "usado_gb": round(disco.used / (1024 ** 3), 1),
        "porcentagem": disco.percent,
    }


def pegar_uso_rede():
    """retorna dados de upload e download desde o boot"""
    rede = psutil.net_io_counters()
    return {
        "enviado_mb": round(rede.bytes_sent / (1024 ** 2), 1),
        "recebido_mb": round(rede.bytes_recv / (1024 ** 2), 1),
    }


def verificar_alertas(cpu, ram, disco):
    """checa se algum valor passou do limite e retorna os alertas"""
    alertas = []

    if cpu > LIMITE_CPU:
        alertas.append(f"  [!] CPU em {cpu}% — acima do limite ({LIMITE_CPU}%)")

    if ram["porcentagem"] > LIMITE_RAM:
        alertas.append(f"  [!] RAM em {ram['porcentagem']}% — acima do limite ({LIMITE_RAM}%)")

    if disco["porcentagem"] > LIMITE_DISCO:
        alertas.append(f"  [!] DISCO em {disco['porcentagem']}% — acima do limite ({LIMITE_DISCO}%)")

    return alertas


def exibir_painel(cpu, ram, disco, rede, alertas, ciclo_atual):
    """monta e exibe o painel no terminal"""
    agora = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    info = pegar_info_sistema()

    limpar_tela()

    print("=" * 50)
    print("         PC MONITOR — Saude do Sistema")
    print("=" * 50)
    print(f"  Maquina:  {info['maquina']}")
    print(f"  SO:       {info['so']} {info['versao'][:20]}")
    print(f"  Hora:     {agora}")
    print("-" * 50)

    # CPU
    barra_cpu = montar_barra(cpu)
    print(f"  CPU:      {barra_cpu} {cpu}%")

    # RAM
    barra_ram = montar_barra(ram["porcentagem"])
    print(f"  RAM:      {barra_ram} {ram['porcentagem']}%")
    print(f"            {ram['usada_gb']}GB / {ram['total_gb']}GB")

    # DISCO
    barra_disco = montar_barra(disco["porcentagem"])
    print(f"  DISCO:    {barra_disco} {disco['porcentagem']}%")
    print(f"            {disco['usado_gb']}GB / {disco['total_gb']}GB")

    # REDE
    print("-" * 50)
    print(f"  REDE:     ↑ {rede['enviado_mb']}MB  ↓ {rede['recebido_mb']}MB")

    # ALERTAS
    print("-" * 50)
    if alertas:
        for alerta in alertas:
            print(alerta)
    else:
        print("  [OK] Tudo normal!")

    print("=" * 50)

    # mostra ciclo atual se tiver limite
    if CICLOS > 0:
        print(f"  Ciclo {ciclo_atual}/{CICLOS} | Atualiza a cada {INTERVALO}s")
    else:
        print(f"  Rodando... | Atualiza a cada {INTERVALO}s | Ctrl+C pra sair")

    print()


def montar_barra(porcentagem):
    """monta uma barra visual tipo [████████░░] pro terminal"""
    tamanho = 20
    preenchido = int(porcentagem / 100 * tamanho)
    vazio = tamanho - preenchido
    return f"[{'█' * preenchido}{'░' * vazio}]"


def main():
    """funcao principal — roda o loop de monitoramento"""
    print("Iniciando PC Monitor...")
    print(f"Limites: CPU>{LIMITE_CPU}% | RAM>{LIMITE_RAM}% | Disco>{LIMITE_DISCO}%")
    time.sleep(2)

    ciclo = 0

    try:
        while True:
            ciclo += 1

            # coleta os dados
            cpu = pegar_uso_cpu()
            ram = pegar_uso_ram()
            disco = pegar_uso_disco()
            rede = pegar_uso_rede()

            # verifica alertas
            alertas = verificar_alertas(cpu, ram, disco)

            # exibe no terminal
            exibir_painel(cpu, ram, disco, rede, alertas, ciclo)

            # se tem limite de ciclos e chegou no fim, para
            if CICLOS > 0 and ciclo >= CICLOS:
                print("Monitoramento finalizado!")
                break

            # espera o intervalo antes de verificar de novo
            time.sleep(INTERVALO)

    except KeyboardInterrupt:
        # ctrl+c pra sair de forma limpa
        print("\nMonitor encerrado pelo usuario.")


# roda o programa
if __name__ == "__main__":
    main()