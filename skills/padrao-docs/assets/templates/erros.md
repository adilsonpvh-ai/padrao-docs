# Catálogo de erros · <Projeto>
Padrão dos códigos: `[A-Z]{2,5}-\d{3}` · Definidos em: <arquivo ou pasta onde nascem>

| Código   | O que significa                     | Onde ocorre                      | Causa provável           | O que fazer                |
|----------|-------------------------------------|----------------------------------|--------------------------|----------------------------|
| AUTH-001 | Sessão expirada ("Entre de novo")   | `src/auth/sessao.ts` (validar)   | Token passou da validade | Entrar de novo             |
| PAG-002  | Pagamento recusado pelo gateway     | `src/pagamentos/cobrar.ts`       | Cartão negado ou limite  | Ver log do gateway         |

Uma linha por código, inclusive os que a interface mostra. "Onde ocorre": todo arquivo que
lança o código, entre crases (com a função entre parênteses, se ajudar); o verificador
confere que o código está lá. Mensagem mostrada ao usuário vai entre aspas em "O que
significa". "Padrão dos códigos" é a regex do formato do projeto; sem ela, o verificador
usa a padrão da seção 16.

## Erros sem código
| Onde                    | O que lança                     | Decisão                       |
|-------------------------|---------------------------------|-------------------------------|
| `scripts/migrar.py`     | erro de conexão, sai do script  | sem código: uso interno       |
