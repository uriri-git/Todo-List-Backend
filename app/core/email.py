"""Envio de e-mail: contrato, implementação Resend e fallback para terminal."""

from __future__ import annotations

from abc import ABC, abstractmethod

import httpx

from app.core.exceptions import FalhaNoEnvioDeEmail


class EnviadorDeEmail(ABC):
    """Contrato de quem sabe enviar um e-mail."""

    @abstractmethod
    def enviar(self, para: str, assunto: str, html: str) -> None:
        """Envia o e-mail ou levanta FalhaNoEnvioDeEmail."""


class EnviadorResend(EnviadorDeEmail):
    """Envia e-mails pela API HTTP do Resend."""

    URL = "https://api.resend.com/emails"

    def __init__(
        self,
        chave: str,
        remetente: str,
        transporte: httpx.BaseTransport | None = None,
    ) -> None:
        self._chave = chave
        self._remetente = remetente
        self._transporte = transporte

    def enviar(self, para: str, assunto: str, html: str) -> None:
        corpo = {"from": self._remetente, "to": [para], "subject": assunto, "html": html}
        try:
            with httpx.Client(timeout=10, transport=self._transporte) as cliente:
                resposta = cliente.post(
                    self.URL,
                    headers={"Authorization": f"Bearer {self._chave}"},
                    json=corpo,
                )
        except httpx.HTTPError as erro:
            raise FalhaNoEnvioDeEmail() from erro

        if resposta.is_error:
            print(f"[Resend] {resposta.status_code}: {resposta.text}")
            raise FalhaNoEnvioDeEmail()


class EnviadorNoConsole(EnviadorDeEmail):
    """Fallback para desenvolvimento sem chave: imprime o e-mail no terminal."""

    def enviar(self, para: str, assunto: str, html: str) -> None:
        print(
            f"\n[E-mail NÃO enviado: RESEND_API_KEY vazia]"
            f"\nPara: {para}\nAssunto: {assunto}\n{html}\n"
        )
