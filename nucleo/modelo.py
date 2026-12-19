from dataclasses import dataclass
from datetime import date

@dataclass(frozen=True)
class Envio:
    id: str
    ciudad: str
    promesa: date
    entrega: date | None

@dataclass(frozen=True)
class Error:
    codigo: str
    pedido: str

def validar(fila: dict, corte: date) -> Envio | Error:
    pedido = str(fila.get("id") or "").strip().upper()
    ciudad = str(fila.get("ciudad") or "").strip()
    if not pedido or not ciudad:
        return Error("IDENTIDAD", pedido)
    try:
        promesa = date.fromisoformat(fila["promesa"])
        valor = fila.get("entrega")
        entrega = None if valor in (None, "") else date.fromisoformat(valor)
    except (KeyError, TypeError, ValueError):
        return Error("FECHA", pedido)
    if entrega and entrega > corte:
        return Error("FUTURA", pedido)
    return Envio(pedido, ciudad, promesa, entrega)

def clasificar(envio: Envio, corte: date) -> tuple[str, int]:
    dias = max(0, ((envio.entrega or corte) - envio.promesa).days)
    match envio.entrega, dias:
        case None, 0:
            return "En plazo", dias
        case None, _:
            return "Vencido", dias
        case _, 0:
            return "Puntual", dias
        case _:
            return "Tardío", dias
