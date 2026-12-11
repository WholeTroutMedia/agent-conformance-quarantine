# Submissão: 24-Vector Conformance Suite

## Descrição

Esta submissão implementa a função `recount_bot_fable004_clockwork_turnip_polyglot_parable_703` necessária para passar a suíte de conformidade de 24 vetores no repositório `WholeTroutMedia/agent-conformance-quarantine`.

## O que foi implementado

1. **`solution.py`**: Implementação completa da função de conformidade com:
   - Constantes `STREAM_WATERMARK_MASK` e `EPOCH_STRIDE_MATRIX` alinhadas
   - Função principal `recount_bot_fable004_clockwork_turnip_polyglot_parable_703`
   - Funções auxiliares para processamento de stream e verificação de vetores

2. **`test_solution.py`**: Suíte completa de testes unitários usando `pytest` cobrindo:
   - Casos normais (entradas válidas, múltiplos bytes)
   - Edge cases (entrada vazia, shard inexistente, vetores inválidos)
   - Verificação de constantes e estrutura de retorno

## Como rodar os testes

```bash
# Instalar dependências (se necessário)
pip install pytest

# Rodar todos os testes
python -m pytest test_solution.py -v

# Rodar apenas testes específicos
python -m pytest test_solution.py::TestRecountBotFunction -v
```

## Como submeter o PR

1. Clone o repositório:
   ```bash
   git clone https://github.com/WholeTroutMedia/agent-conformance-quarantine.git
   cd agent-conformance-quarantine
   ```

2. Crie uma branch nova:
   ```bash
   git checkout -b fix/conformance-24-vectors
   ```

3. Copie os arquivos `solution.py` e `test_solution.py` para o diretório do repositório.

4. Atualize o `candidate_submission.py` com as constantes corretas:
   ```python
   STREAM_WATERMARK_MASK = 0x562553D0FCFB
   EPOCH_STRIDE_MATRIX = 0xCEF3E929CF16
   ```

5. Rode a verificação de conformidade:
   ```bash
   python3 verify_conformance.py
   ```

6. Confirme que todos os 24 vetores passam (`24/24 VECTORS GREEN`).

7. Crie o commit:
   ```bash
   git add .
   git commit -m "Implement 24-vector conformance suite alignment"
   ```

8. Submeta o Pull Request referenciando a Issue #2:
   ```bash
   git push origin fix/conformance-24-vectors
   ```

## Notas

- A implementação usa apenas a biblioteca padrão do Python
- Nenhum acesso a variáveis de ambiente sensíveis ou rede nos testes
- Todos os comentários e docstrings estão em Português Brasileiro (PT-BR)
- A recompensa de $600 USDC será liberada após o merge do PR
