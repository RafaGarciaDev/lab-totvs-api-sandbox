# 🔬 Lab: TOTVS API Sandbox

> Exploração da **API REST nativa do TOTVS Protheus**. Documenta endpoints, implementa OAuth2, paginação automática e tratamento completo de erros HTTP.

---

## 📋 Endpoints Explorados

| Endpoint | Tabela | Descrição |
|----------|--------|-----------|
| `/api/fat/v1/purchaseOrders` | SC7 | Pedidos de compra |
| `/api/fat/v1/salesOrders` | SC5/SC6 | Pedidos de venda |
| `/api/est/v1/productBalance` | SB2 | Saldo de estoque |
| `/api/fin/v1/accountsReceivable` | SE1 | Contas a receber |
| `/api/fin/v1/accountsPayable` | SE2 | Contas a pagar |

## 🚀 Uso

```bash
pip install -r requirements.txt

# Modo sandbox (simulado)
python main.py --sandbox

# Lista endpoints disponíveis
python main.py --list

# Testa um endpoint específico
python main.py --endpoint compras

# Exporta catálogo como JSON
python main.py --export catalog/endpoints.json
```

## 🔐 Autenticação OAuth2

O Protheus usa **client_credentials flow**:
```
POST /api/oauth2/v1/token
Content-Type: application/x-www-form-urlencoded

grant_type=client_credentials&client_id=XXX&client_secret=YYY
```

## 📄 Licença

MIT — Rafael Garcia
