 # pc-monitor

Script Python que monitora a saude do PC em tempo real pelo terminal.

Mostra CPU, RAM, disco e rede com barras visuais e alertas
quando algum recurso passa do limite configurado.

## Como rodar
```bash
pip install psutil
python monitor.py
```

## Configuracao

Edite o `config.py` pra ajustar os limites de alerta
e o intervalo entre verificacoes.

## Tecnologias

- Python 3
- psutil