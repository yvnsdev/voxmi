import requests
import json

# 1. Login
login_url = "http://localhost:8000/auth/login"
login_data = {"email": "gerente.a@voxmi.cl", "password": "empresa123"}
login_res = requests.post(login_url, json=login_data)
print("Login response:", login_res.status_code)
print("Login body:", login_res.json())

if login_res.status_code != 200:
    exit()

token = login_res.json()["data"]["access_token"]
print(f"Token obtenido: {token[:50]}...")

# 2. Ejecutar simulación
simulacion_url = "http://localhost:8000/simulacion/ejecutar?organizacion_id=aadc8505-fa4a-4749-aa9a-4406817cb670&meses=6"
headers = {"Authorization": f"Bearer {token}"}
simulacion_res = requests.post(simulacion_url, headers=headers, json={})
print("Simulación response:", simulacion_res.status_code)
print("Simulación body:", simulacion_res.text)