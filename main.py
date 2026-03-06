"""TOTVS API Sandbox — Catálogo de endpoints e exploração"""
from __future__ import annotations

import json
import random
import sys
from datetime import date, timedelta
from typing import Any

from loguru import logger


ENDPOINT_CATALOG = {
    "compras": {
        "endpoint": "/api/fat/v1/purchaseOrders",
        "tabela": "SC7",
        "metodos": ["GET", "POST", "PUT"],
        "descricao": "Pedidos de compra — consulta e criação",
        "filtros": ["status", "supplier", "startDate", "endDate", "page", "pageSize"],
        "campos_resposta": ["orderId", "supplier", "product", "quantity", "price", "deliveryDate", "status"],
        "status_possiveis": ["Pendente", "Liberado", "Aprovado", "Encerrado"],
        "erros_comuns": {
            "401": "Token expirado — fazer refresh OAuth2",
            "404": "Pedido não encontrado",
            "422": "Dados inválidos na criação",
        },
    },
    "estoque": {
        "endpoint": "/api/est/v1/productBalance",
        "tabela": "SB2",
        "metodos": ["GET"],
        "descricao": "Saldo de estoque por produto/filial/armazém",
        "filtros": ["product", "branch", "warehouse", "page", "pageSize"],
        "campos_resposta": ["product", "description", "branch", "warehouse", "balance", "minBalance", "maxBalance", "unit"],
        "erros_comuns": {
            "401": "Token expirado",
            "429": "Rate limit — aguardar Retry-After header",
        },
    },
    "contas_receber": {
        "endpoint": "/api/fin/v1/accountsReceivable",
        "tabela": "SE1",
        "metodos": ["GET"],
        "descricao": "Contas a receber (títulos em aberto e recebidos)",
        "filtros": ["customer", "dueDate", "status", "page", "pageSize"],
        "campos_resposta": ["titleId", "customer", "dueDate", "value", "balance", "status", "type"],
        "erros_comuns": {
            "401": "Token expirado",
            "503": "Protheus em manutenção",
        },
    },
    "contas_pagar": {
        "endpoint": "/api/fin/v1/accountsPayable",
        "tabela": "SE2",
        "metodos": ["GET"],
        "descricao": "Contas a pagar (títulos em aberto e pagos)",
        "filtros": ["supplier", "dueDate", "status", "page"],
        "campos_resposta": ["titleId", "supplier", "dueDate", "value", "paidValue", "status"],
        "erros_comuns": {"401": "Token expirado"},
    },
    "produtos": {
        "endpoint": "/api/est/v1/products",
        "tabela": "SB1",
        "metodos": ["GET", "POST", "PUT"],
        "descricao": "Mestre de produtos (SB1)",
        "filtros": ["code", "group", "active", "page"],
        "campos_resposta": ["code", "description", "unit", "type", "group", "active", "createdAt"],
        "erros_comuns": {"401": "Token expirado", "409": "Produto já cadastrado"},
    },
}


class TOTVSSandbox:
    """Sandbox para exploração da API TOTVS em modo simulado."""

    def __init__(self) -> None:
        self._token = "sandbox_token_protheus_abc123"
        logger.info("🟠 TOTVS API Sandbox inicializado (modo simulado)")

    def list_endpoints(self) -> None:
        print("\n📋 Endpoints TOTVS Protheus catalogados:\n")
        print(f"{'Nome':<20} {'Tabela':<8} {'Endpoint':<45} {'Métodos'}")
        print("-" * 90)
        for name, ep in ENDPOINT_CATALOG.items():
            metodos = ", ".join(ep["metodos"])
            print(f"{name:<20} {ep['tabela']:<8} {ep['endpoint']:<45} {metodos}")

    def explore(self, endpoint_key: str) -> None:
        ep = ENDPOINT_CATALOG.get(endpoint_key)
        if not ep:
            print(f"❌ Endpoint '{endpoint_key}' não catalogado")
            return

        print(f"\n{'='*60}")
        print(f"🔗 {ep['endpoint']}")
        print(f"{'='*60}")
        print(f"Tabela Protheus : {ep['tabela']}")
        print(f"Descrição       : {ep['descricao']}")
        print(f"Métodos HTTP    : {', '.join(ep['metodos'])}")
        print(f"\nFiltros disponíveis: {ep['filtros']}")
        print(f"\nCampos na resposta: {ep['campos_resposta']}")
        print("\n⚠️  Erros comuns:")
        for code, msg in ep["erros_comuns"].items():
            print(f"  HTTP {code}: {msg}")

        print(f"\n📊 Dados simulados (GET {ep['endpoint']}?page=1&pageSize=3):")
        sample = self._simulate_response(endpoint_key)
        print(json.dumps(sample, indent=2, ensure_ascii=False, default=str))

    def _simulate_response(self, key: str) -> dict:
        generators = {
            "compras": self._gen_compras,
            "estoque": self._gen_estoque,
            "contas_receber": self._gen_cr,
            "contas_pagar": self._gen_cp,
            "produtos": self._gen_produtos,
        }
        items = generators.get(key, lambda: [])()
        return {"items": items[:3], "hasNext": True, "total": random.randint(50, 500)}

    def _gen_compras(self):
        return [{"orderId": f"SC7{i:06d}", "supplier": f"F{i:05d}", "product": f"P{i:05d}",
                 "quantity": round(random.uniform(10, 200), 2), "price": round(random.uniform(5, 1000), 2),
                 "deliveryDate": (date.today() + timedelta(days=random.randint(5, 30))).isoformat(),
                 "status": random.choice(["Pendente", "Liberado", "Aprovado"])} for i in range(1, 4)]

    def _gen_estoque(self):
        return [{"product": f"P{i:05d}", "description": f"Produto {i}", "branch": "01",
                 "warehouse": f"0{i}", "balance": round(random.uniform(0, 500), 2),
                 "minBalance": 20.0, "unit": "UN"} for i in range(1, 4)]

    def _gen_cr(self):
        return [{"titleId": f"CR{i:06d}", "customer": f"C{i:05d}",
                 "dueDate": (date.today() + timedelta(days=random.randint(-30, 60))).isoformat(),
                 "value": round(random.uniform(500, 50000), 2), "status": random.choice(["Aberto", "Recebido"])} for i in range(1, 4)]

    def _gen_cp(self):
        return [{"titleId": f"CP{i:06d}", "supplier": f"F{i:05d}",
                 "dueDate": (date.today() + timedelta(days=random.randint(-30, 30))).isoformat(),
                 "value": round(random.uniform(1000, 100000), 2), "status": random.choice(["Aberto", "Pago"])} for i in range(1, 4)]

    def _gen_produtos(self):
        return [{"code": f"P{i:05d}", "description": f"Produto TOTVS {i}",
                 "unit": random.choice(["UN", "KG"]), "active": True} for i in range(1, 4)]

    def export_catalog(self, path: str) -> None:
        import pathlib
        pathlib.Path(path).parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(ENDPOINT_CATALOG, f, indent=2, ensure_ascii=False)
        logger.success(f"✅ Catálogo exportado: {path}")


if __name__ == "__main__":
    import argparse
    logger.remove()
    logger.add(sys.stdout, format="<green>{time:HH:mm:ss}</green> | <level>{level}</level> | {message}")

    parser = argparse.ArgumentParser(description="TOTVS API Sandbox")
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--sandbox", action="store_true")
    parser.add_argument("--endpoint", help="Nome do endpoint para explorar")
    parser.add_argument("--export", metavar="FILE")
    args = parser.parse_args()

    sandbox = TOTVSSandbox()

    if args.export:
        sandbox.export_catalog(args.export)
    elif args.endpoint:
        sandbox.explore(args.endpoint)
    elif args.list or args.sandbox:
        sandbox.list_endpoints()
        if args.sandbox:
            for key in ENDPOINT_CATALOG:
                sandbox.explore(key)
    else:
        parser.print_help()
