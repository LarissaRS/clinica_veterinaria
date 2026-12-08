from fastapi.testclient import TestClient

from clinica.api import app, servicos
from clinica.servicos import Servicos


def test_integracao_api(pool, dados_base):
    app.dependency_overrides[servicos] = lambda: Servicos(pool)
    client = TestClient(app)
    try:
        assert sum(len(v) for v in app.openapi()["paths"].values()) == 24
        tutor = client.post("/tutores", json={"nome": "Tutor API"})
        assert tutor.status_code == 201, tutor.text
        tutor_id = tutor.json()["id"]
        assert client.get(f"/tutores/{tutor_id}").status_code == 200
        animal = client.post(
            "/animais",
            json={"tutor_id": tutor_id, "nome": "Rex", "sexo": "M", "especie": "Cachorro"},
        )
        assert animal.status_code == 201, animal.text
        animal_id = animal.json()["id"]
        vet = client.post(
            "/veterinarios", json={"crmv": "CRMV-API-1", "nome": "Dra. API"}
        )
        assert vet.status_code == 201, vet.text
        vet_id = vet.json()["id"]
        assert client.get(f"/veterinarios/{vet_id}").status_code == 200
        lista = client.get("/veterinarios", params={"crmv": "CRMV-API-1"})
        assert lista.status_code == 200
        assert lista.json()[0]["id"] == vet_id
        atualizado = client.patch(
            f"/veterinarios/{vet_id}", json={"especialidade": "Dermatologia"}
        )
        assert atualizado.status_code == 200, atualizado.text
        consulta = client.post(
            "/atendimentos",
            json={
                "animal_id": animal_id,
                "veterinario_id": vet_id,
                "data_consulta": "2026-12-01",
                "motivo": "Vacina",
                "exames": [{"tipo": "Hemograma", "data_solicitacao": "2026-12-01"}],
                "prescricoes": [{"medicamento_id": dados_base["medicamento_id"]}],
            },
        )
        assert consulta.status_code == 201, consulta.text
        relatorios = {
            "historico-animal": {"animal_id": animal_id},
            "consultas-periodo": {"inicio": "2026-01-01", "fim": "2026-12-31"},
            "exames-solicitados": {},
            "medicamentos-especialidade": {"especialidade": "Dermatologia"},
            "frequencia-especie": {},
            "medicamentos-prescritos": {"minimo": 1},
            "resumo-atendimentos": {},
            "veterinarios-atendimentos": {"minimo": 0},
        }
        for nome, params in relatorios.items():
            resposta = client.get(f"/relatorios/{nome}", params=params)
            assert resposta.status_code == 200, resposta.text
            assert isinstance(resposta.json(), list)
        assert client.delete(f"/veterinarios/{vet_id}").status_code == 409
        outro = client.post("/veterinarios", json={"crmv": "CRMV-API-2", "nome": "Dr. API"})
        assert outro.status_code == 201, outro.text
        outro_id = outro.json()["id"]
        assert client.delete(f"/veterinarios/{outro_id}").status_code == 204
        assert client.get(f"/veterinarios/{outro_id}").status_code == 404
        assert client.post("/veterinarios", json={"nome": ""}).status_code == 422
    finally:
        client.close()
        app.dependency_overrides.pop(servicos, None)
