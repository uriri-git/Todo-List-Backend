"""Endpoints de cadastro, login, consulta e recuperação de senha."""

from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.api.dependencias import UsuarioAtual, obter_senha_servico, obter_usuario_servico
from app.schemas import (
    EsqueciSenhaIn,
    MensagemOut,
    RedefinirSenhaIn,
    SessaoOut,
    UsuarioCreate,
    UsuarioLogin,
    UsuarioOut,
)
from app.services import SenhaServico, UsuarioServico

router = APIRouter(prefix="/usuarios", tags=["Usuários"])
ServicoUsuario = Annotated[UsuarioServico, Depends(obter_usuario_servico)]
ServicoSenha = Annotated[SenhaServico, Depends(obter_senha_servico)]


def _sessao_out(sessao) -> SessaoOut:
    return SessaoOut(
        access_token=sessao.token.valor,
        expira_em=sessao.token.expira_em,
        usuario=sessao.usuario,
    )


@router.post("", response_model=UsuarioOut, status_code=status.HTTP_201_CREATED, summary="Cadastrar usuário")
def cadastrar_usuario(dados: UsuarioCreate, servico: ServicoUsuario) -> UsuarioOut:
    return servico.cadastrar(nome=dados.nome, email=str(dados.email), senha=dados.senha)


@router.post("/login", response_model=SessaoOut, summary="Entrar na conta")
def login(dados: UsuarioLogin, servico: ServicoUsuario) -> SessaoOut:
    return _sessao_out(servico.entrar(email=str(dados.email), senha=dados.senha))


@router.get("/me", response_model=UsuarioOut, summary="Consultar usuário autenticado")
def usuario_atual(usuario: UsuarioAtual) -> UsuarioOut:
    return usuario


@router.post(
    "/esqueci-senha",
    response_model=MensagemOut,
    summary="Pedir o link para redefinir a senha",
    responses={503: {"description": "O serviço de e-mail não respondeu"}},
)
def esqueci_senha(dados: EsqueciSenhaIn, servico: ServicoSenha) -> MensagemOut:
    """Responde igual para conta existente e inexistente, evitando enumeração de usuários."""
    servico.solicitar_redefinicao(str(dados.email))
    return MensagemOut(
        mensagem="Se o e-mail estiver cadastrado, você vai receber um link para criar uma nova senha."
    )


@router.post(
    "/redefinir-senha",
    response_model=MensagemOut,
    summary="Criar uma nova senha com o link do e-mail",
    responses={422: {"description": "Link inválido, vencido ou já usado"}},
)
def redefinir_senha(dados: RedefinirSenhaIn, servico: ServicoSenha) -> MensagemOut:
    servico.redefinir(dados.token, dados.nova_senha)
    return MensagemOut(mensagem="Senha alterada. Entre com a nova senha.")
