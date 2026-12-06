# Simepar para o Home Assistant

Integração com a previsão do tempo do [SIMEPAR](https://www.simepar.br) (Paraná). Cria, por município, uma entidade `weather` com as condições atuais e as previsões diária (até 15 dias) e horária, e sensores de chuva: chuva agora, chuva prevista hoje e amanhã (mm) e probabilidade de chuva hoje e amanhã (%).

O cliente do SIMEPAR fica embutido em `custom_components/simepar/pysimepar.py`; não é preciso instalar a biblioteca `pysimepar` do PyPI.

## Instalação

**HACS:** adicione `https://github.com/clyra/simepar` como repositório personalizado do tipo *Integration*, instale e reinicie o Home Assistant.

**Manual:** copie a pasta `custom_components/simepar` para `config/custom_components/` e reinicie.

## Configuração

Em *Configurações > Dispositivos e serviços > Adicionar integração*, procure **Simepar** e informe o código IBGE do município. É o número no fim da URL da previsão no site do SIMEPAR, por exemplo `4106902` para Curitiba.

A configuração por YAML (`sensor: - platform: simepar`) da versão 0.x não existe mais. Remova esse bloco do `configuration.yaml`. Os sensores de chuva substituem os antigos `rain_*`. Para obter outro valor isolado (temperatura, umidade etc.), use um template sobre a entidade weather, por exemplo `{{ state_attr('weather.simepar', 'humidity') }}`, ou a ação `weather.get_forecasts` para as previsões.

## Dados

| Atributo | Origem |
|---|---|
| condição, umidade, pressão, índice UV, visibilidade | previsão horária da hora atual |
| temperatura, sensação térmica, vento, rajada | condições atuais |

Os dados são atualizados a cada 15 minutos.
