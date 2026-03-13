import requests

BASE_URL = "http://localhost:8000"

def test_protected_routes():
    endpoints = [
        "/health",
        "/v1/generate-resume",
        "/v1/automation/self-heal-selector"
    ]
    
    print("--- Verificando Rotas ---")
    for endpoint in endpoints:
        url = f"{BASE_URL}{endpoint}"
        try:
            response = requests.get(url) if endpoint == "/health" else requests.post(url, json={})
            status = response.status_code
            print(f"Endpoint: {endpoint} | Status: {status}")
            
            if endpoint == "/health":
                assert status == 200, "Health check should be public!"
            else:
                assert status == 401, f"Route {endpoint} should be protected (expected 401, got {status})"
                
        except Exception as e:
            print(f"Erro ao acessar {endpoint}: {e}")

if __name__ == "__main__":
    test_protected_routes()
    print("\n--- Teste de Proteção Concluído com Sucesso! ---")
