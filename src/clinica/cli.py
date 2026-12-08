import argparse
import json
import os
import sys
from dataclasses import asdict, is_dataclass
from datetime import date

import psycopg
from psycopg_pool import PoolTimeout
from pydantic import ValidationError

from clinica.banco import criar_banco, criar_esquema, povoar
from clinica.config import carregar
from clinica.db import criar_pool
from clinica.dto import (
    AnimalCreate,
    AnimalUpdate,
    AtendimentoCreate,
    ExameItem,
    PrescricaoItem,
    TutorAlteracao,
    TutorNovo,
    VeterinarioCreate,
    VeterinarioUpdate,
)
from clinica.erros import (
    DadosInvalidos,
    Duplicidade,
    ErroDominio,
    NaoEncontrado,
    ReferenciaInvalida,
    RegraViolada,
)
from clinica.mensagens import mensagens
from clinica.servicos.animal import AnimalServico
from clinica.servicos.atendimento import AtendimentoServico
from clinica.servicos.relatorios import RelatoriosServico
from clinica.servicos.tutor import TutorServico
from clinica.servicos.veterinario import VeterinarioServico


def _imprimir(dado) -> None:
    def _conv(obj):
        if is_dataclass(obj):
            return asdict(obj)
        if hasattr(obj, "model_dump"):
            return obj.model_dump()
        return str(obj)

    print(json.dumps(dado, default=_conv, ensure_ascii=False, indent=2))


def construir_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="clinica", description="CLI da Clínica Veterinária")
    sub = parser.add_subparsers(dest="recurso", required=True)

    # --- BANCO ---
    p_banco = sub.add_parser("banco", help="Criar e povoar o banco")
    sb = p_banco.add_subparsers(dest="acao", required=True)
    b_criar = sb.add_parser("criar")
    b_criar.add_argument("--recriar", action="store_true", help="Apaga e recria o esquema")
    b_povoar = sb.add_parser("povoar")
    b_povoar.add_argument("--limpar", action="store_true", help="Substitui os dados existentes")

    # --- TUTOR ---
    p_tutor = sub.add_parser("tutor", help="Operações de Tutor")
    st = p_tutor.add_subparsers(dest="acao", required=True)

    t_criar = st.add_parser("criar")
    t_criar.add_argument("--nome", required=True)

    t_obter = st.add_parser("obter")
    t_obter.add_argument("id", type=int)

    t_listar = st.add_parser("listar")
    t_listar.add_argument("--nome")
    t_listar.add_argument("--limite", type=int, default=20)
    t_listar.add_argument("--pagina", type=int, default=1)

    t_atualizar = st.add_parser("atualizar")
    t_atualizar.add_argument("id", type=int)
    t_atualizar.add_argument("--nome")

    t_remover = st.add_parser("remover")
    t_remover.add_argument("id", type=int)

    # --- ANIMAL ---
    p_animal = sub.add_parser("animal", help="Operações de Animal")
    sa = p_animal.add_subparsers(dest="acao", required=True)

    a_criar = sa.add_parser("criar")
    a_criar.add_argument("--tutor-id", type=int, required=True)
    a_criar.add_argument("--nome", required=True)
    a_criar.add_argument("--sexo", required=True)
    a_criar.add_argument("--especie", required=True)
    a_criar.add_argument("--data-nascimento")
    a_criar.add_argument("--raca")

    a_obter = sa.add_parser("obter")
    a_obter.add_argument("id", type=int)

    a_listar = sa.add_parser("listar")
    a_listar.add_argument("--tutor-id", type=int)
    a_listar.add_argument("--especie")
    a_listar.add_argument("--sexo")
    a_listar.add_argument("--nome")
    a_listar.add_argument("--limite", type=int, default=20)
    a_listar.add_argument("--pagina", type=int, default=1)

    a_atualizar = sa.add_parser("atualizar")
    a_atualizar.add_argument("id", type=int)
    a_atualizar.add_argument("--tutor-id", type=int)
    a_atualizar.add_argument("--nome")
    a_atualizar.add_argument("--sexo")
    a_atualizar.add_argument("--especie")
    a_atualizar.add_argument("--data-nascimento")
    a_atualizar.add_argument("--raca")

    a_remover = sa.add_parser("remover")
    a_remover.add_argument("id", type=int)

    # --- VETERINÁRIO ---
    p_vet = sub.add_parser("veterinario", help="Operações de Veterinário")
    sv = p_vet.add_subparsers(dest="acao", required=True)

    v_criar = sv.add_parser("criar")
    v_criar.add_argument("--crmv", required=True)
    v_criar.add_argument("--nome", required=True)
    v_criar.add_argument("--especialidade")

    v_obter = sv.add_parser("obter")
    v_obter.add_argument("id", type=int)

    v_listar = sv.add_parser("listar")
    v_listar.add_argument("--nome")
    v_listar.add_argument("--especialidade")
    v_listar.add_argument("--crmv")
    v_listar.add_argument("--limite", type=int, default=20)
    v_listar.add_argument("--pagina", type=int, default=1)

    v_atualizar = sv.add_parser("atualizar")
    v_atualizar.add_argument("id", type=int)
    v_atualizar.add_argument("--crmv")
    v_atualizar.add_argument("--nome")
    v_atualizar.add_argument("--especialidade")

    v_remover = sv.add_parser("remover")
    v_remover.add_argument("id", type=int)

    # --- ATENDIMENTO TRANSACIONAL ---
    p_atend = sub.add_parser("atendimento", help="Registrar atendimento completo")
    p_atend.add_argument("--animal-id", type=int, required=True)
    p_atend.add_argument("--veterinario-id", type=int, required=True)
    p_atend.add_argument("--data", required=True)
    p_atend.add_argument("--motivo", required=True)
    p_atend.add_argument("--observacoes")
    p_atend.add_argument("--exame", action="append", default=[])
    p_atend.add_argument("--medicamento-id", type=int, action="append", default=[])

    # --- RELATÓRIOS ---
    p_rel = sub.add_parser("relatorios", help="Relatórios do TP2 e agregações")
    sr = p_rel.add_subparsers(dest="acao", required=True)

    r1 = sr.add_parser("historico-animal")
    r1.add_argument("animal_id", type=int)

    r2 = sr.add_parser("consultas-periodo")
    r2.add_argument("--inicio", required=True)
    r2.add_argument("--fim", required=True)

    sr.add_parser("exames-solicitados")

    r4 = sr.add_parser("medicamentos-especialidade")
    r4.add_argument("--especialidade", action="append", required=True)

    sr.add_parser("frequencia-especie")

    r6 = sr.add_parser("medicamentos-prescritos")
    r6.add_argument("--minimo", type=int, default=2)

    sr.add_parser("resumo-atendimentos")

    r8 = sr.add_parser("veterinarios-atendimentos")
    r8.add_argument("--minimo", type=int, default=0)

    return parser


def main(argv: list[str] | None = None) -> int:
    args = construir_parser().parse_args(argv)
    pool = None

    try:
        if args.recurso == "banco":
            cfg = carregar()
            if args.acao == "criar":
                criar_banco(cfg.conninfo, os.environ["PGDATABASE"])
                criar_esquema(cfg.conninfo, recriar=args.recriar)
                print("Esquema criado com sucesso.")
            elif args.acao == "povoar":
                total = povoar(cfg.conninfo, limpar=args.limpar)
                print(f"Total de tutores: {total}")
            return 0

        pool = criar_pool(min_size=1)
        if args.recurso == "tutor":
            srv = TutorServico(pool)
            if args.acao == "criar":
                _imprimir(srv.criar(TutorNovo(nome=args.nome)))
            elif args.acao == "obter":
                _imprimir(srv.obter(args.id))
            elif args.acao == "listar":
                _imprimir(srv.listar(nome=args.nome, limite=args.limite, pagina=args.pagina))
            elif args.acao == "atualizar":
                dados = {k: v for k, v in {"nome": args.nome}.items() if v is not None}
                _imprimir(srv.atualizar(args.id, TutorAlteracao(**dados)))
            elif args.acao == "remover":
                srv.remover(args.id)
                print(f"Tutor {args.id} removido com sucesso.")

        elif args.recurso == "animal":
            srv = AnimalServico(pool)
            if args.acao == "criar":
                _imprimir(
                    srv.criar(
                        AnimalCreate(
                            tutor_id=args.tutor_id,
                            nome=args.nome,
                            sexo=args.sexo,
                            especie=args.especie,
                            data_nascimento=args.data_nascimento,
                            raca=args.raca,
                        )
                    )
                )
            elif args.acao == "obter":
                _imprimir(srv.obter(args.id))
            elif args.acao == "listar":
                _imprimir(
                    srv.listar(
                        tutor_id=args.tutor_id,
                        especie=args.especie,
                        sexo=args.sexo,
                        nome=args.nome,
                        limite=args.limite,
                        pagina=args.pagina,
                    )
                )
            elif args.acao == "atualizar":
                campos = {
                    k: v
                    for k, v in {
                        "tutor_id": args.tutor_id,
                        "nome": args.nome,
                        "sexo": args.sexo,
                        "especie": args.especie,
                        "data_nascimento": args.data_nascimento,
                        "raca": args.raca,
                    }.items()
                    if v is not None
                }
                _imprimir(srv.atualizar(args.id, AnimalUpdate(**campos)))
            elif args.acao == "remover":
                srv.remover(args.id)
                print(f"Animal {args.id} removido com sucesso.")

        elif args.recurso == "veterinario":
            srv = VeterinarioServico(pool)
            if args.acao == "criar":
                _imprimir(
                    srv.criar(
                        VeterinarioCreate(
                            crmv=args.crmv,
                            nome=args.nome,
                            especialidade=args.especialidade,
                        )
                    )
                )
            elif args.acao == "obter":
                _imprimir(srv.obter(args.id))
            elif args.acao == "listar":
                _imprimir(
                    srv.listar(
                        nome=args.nome,
                        especialidade=args.especialidade,
                        crmv=args.crmv,
                        limite=args.limite,
                        pagina=args.pagina,
                    )
                )
            elif args.acao == "atualizar":
                campos = {
                    k: v
                    for k, v in {
                        "crmv": args.crmv,
                        "nome": args.nome,
                        "especialidade": args.especialidade,
                    }.items()
                    if v is not None
                }
                _imprimir(srv.atualizar(args.id, VeterinarioUpdate(**campos)))
            elif args.acao == "remover":
                srv.remover(args.id)
                print(f"Veterinário {args.id} removido com sucesso.")

        elif args.recurso == "atendimento":
            data_c = date.fromisoformat(args.data)
            exames = [ExameItem(tipo=t, data_solicitacao=data_c) for t in args.exame]
            prescs = [PrescricaoItem(medicamento_id=m) for m in args.medicamento_id]
            resp = AtendimentoServico(pool).registrar(
                AtendimentoCreate(
                    animal_id=args.animal_id,
                    veterinario_id=args.veterinario_id,
                    data_consulta=data_c,
                    motivo=args.motivo,
                    observacoes=args.observacoes,
                    exames=exames,
                    prescricoes=prescs,
                )
            )
            _imprimir(resp)

        elif args.recurso == "relatorios":
            srv = RelatoriosServico(pool)
            if args.acao == "historico-animal":
                _imprimir(srv.historico_animal(args.animal_id))
            elif args.acao == "consultas-periodo":
                _imprimir(
                    srv.consultas_por_veterinario_periodo(
                        date.fromisoformat(args.inicio),
                        date.fromisoformat(args.fim),
                    )
                )
            elif args.acao == "exames-solicitados":
                _imprimir(srv.tipos_exames_mais_solicitados())
            elif args.acao == "medicamentos-especialidade":
                _imprimir(srv.medicamentos_por_especialidade(args.especialidade))
            elif args.acao == "frequencia-especie":
                _imprimir(srv.frequencia_por_especie_raca())
            elif args.acao == "medicamentos-prescritos":
                _imprimir(srv.medicamentos_mais_prescritos(args.minimo))
            elif args.acao == "resumo-atendimentos":
                _imprimir(srv.resumo_atendimentos())
            elif args.acao == "veterinarios-atendimentos":
                _imprimir(srv.veterinarios_atendimentos(args.minimo))

        return 0
    except ValidationError as e:
        for msg in mensagens(e.errors()):
            print(f"Erro de validação: {msg}", file=sys.stderr)
        return 2
    except NaoEncontrado as e:
        print(f"Não encontrado: {e}", file=sys.stderr)
        return 3
    except (Duplicidade, ReferenciaInvalida) as e:
        print(f"Conflito: {e}", file=sys.stderr)
        return 4
    except (DadosInvalidos, RegraViolada, ErroDominio) as e:
        print(f"Erro: {e}", file=sys.stderr)
        return 5
    except ValueError as e:
        print(f"Valor inválido: {e}", file=sys.stderr)
        return 2
    except (psycopg.Error, PoolTimeout):
        print("Erro de banco de dados; confira a conexão e o esquema.", file=sys.stderr)
        return 1
    finally:
        if pool is not None:
            pool.close()


if __name__ == "__main__":
    raise SystemExit(main())
