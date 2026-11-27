# Bastidores da documentação

> Se você só quer **usar** o método, pode ignorar esta pasta. Vá para o [kit](../kit/).

Aqui ficam os arquivos-fonte que geram a página [`docs/index.html`](../docs/index.html).

| Arquivo | O que é |
|---|---|
| `documentacao.dc.html` | O texto da documentação (fonte editável) |
| `support.js` e `doc-page.js` | O código que monta o layout da página |
| `montar-documento.py` | Copia os prompts do `kit/` para dentro da documentação e gera `docs/index.html` num arquivo único |

## Para atualizar a documentação

1. Edite os prompts em `kit/` ou o texto em `documentacao.dc.html`.
2. Na pasta principal do repositório, rode:

   ```bash
   python3 bastidores/montar-documento.py
   ```

3. Gere o PDF de novo a partir de `docs/index.html` (abra no navegador e use Imprimir > Salvar como PDF) e substitua o arquivo em `docs/`.
