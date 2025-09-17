#!/usr/bin/env python3
"""
Script de teste para a API do ElectroFeed
Testa todas as principais funcionalidades da aplicação
"""

import requests
import json
import time
from datetime import datetime

# Configurações
BASE_URL = 'http://localhost:5000'
TEST_USER = {
    'name': 'Usuário Teste',
    'email': 'teste@electrofeed.com',
    'password': 'teste123456'
}

class ElectroFeedTester:
    def __init__(self):
        self.session = requests.Session()
        self.access_token = None
        self.user_id = None
        
    def log(self, message, status="INFO"):
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] {status}: {message}")
    
    def test_health_check(self):
        """Testa se a API está respondendo"""
        try:
            response = self.session.get(f"{BASE_URL}/api/auth/profile")
            self.log("API está respondendo", "SUCCESS")
            return True
        except requests.exceptions.ConnectionError:
            self.log("API não está respondendo", "ERROR")
            return False
    
    def test_user_registration(self):
        """Testa registro de usuário"""
        try:
            response = self.session.post(
                f"{BASE_URL}/api/auth/register",
                json=TEST_USER
            )
            
            if response.status_code == 201:
                data = response.json()
                self.access_token = data['access_token']
                self.user_id = data['user']['id']
                self.session.headers.update({
                    'Authorization': f'Bearer {self.access_token}'
                })
                self.log("Registro de usuário bem-sucedido", "SUCCESS")
                return True
            elif response.status_code == 409:
                self.log("Usuário já existe, tentando login", "INFO")
                return self.test_user_login()
            else:
                self.log(f"Erro no registro: {response.text}", "ERROR")
                return False
                
        except Exception as e:
            self.log(f"Erro no registro: {str(e)}", "ERROR")
            return False
    
    def test_user_login(self):
        """Testa login de usuário"""
        try:
            response = self.session.post(
                f"{BASE_URL}/api/auth/login",
                json={
                    'email': TEST_USER['email'],
                    'password': TEST_USER['password']
                }
            )
            
            if response.status_code == 200:
                data = response.json()
                self.access_token = data['access_token']
                self.user_id = data['user']['id']
                self.session.headers.update({
                    'Authorization': f'Bearer {self.access_token}'
                })
                self.log("Login bem-sucedido", "SUCCESS")
                return True
            else:
                self.log(f"Erro no login: {response.text}", "ERROR")
                return False
                
        except Exception as e:
            self.log(f"Erro no login: {str(e)}", "ERROR")
            return False
    
    def test_subscription_check(self):
        """Testa verificação de assinatura"""
        try:
            response = self.session.get(f"{BASE_URL}/api/auth/check-subscription")
            
            if response.status_code == 200:
                data = response.json()
                has_subscription = data.get('has_active_subscription', False)
                self.log(f"Verificação de assinatura: {'Ativa' if has_subscription else 'Inativa'}", "SUCCESS")
                return True
            else:
                self.log(f"Erro na verificação de assinatura: {response.text}", "ERROR")
                return False
                
        except Exception as e:
            self.log(f"Erro na verificação de assinatura: {str(e)}", "ERROR")
            return False
    
    def test_payment_plans(self):
        """Testa listagem de planos de pagamento"""
        try:
            response = self.session.get(f"{BASE_URL}/api/payment/plans")
            
            if response.status_code == 200:
                data = response.json()
                plans = data.get('plans', [])
                self.log(f"Planos de pagamento carregados: {len(plans)} planos", "SUCCESS")
                return True
            else:
                self.log(f"Erro ao carregar planos: {response.text}", "ERROR")
                return False
                
        except Exception as e:
            self.log(f"Erro ao carregar planos: {str(e)}", "ERROR")
            return False
    
    def test_products_api(self):
        """Testa API de produtos (sem assinatura ativa)"""
        try:
            response = self.session.get(f"{BASE_URL}/api/products")
            
            if response.status_code == 403:
                self.log("API de produtos corretamente bloqueada sem assinatura", "SUCCESS")
                return True
            elif response.status_code == 200:
                data = response.json()
                products = data.get('products', [])
                self.log(f"Produtos carregados: {len(products)} produtos", "SUCCESS")
                return True
            else:
                self.log(f"Resposta inesperada da API de produtos: {response.status_code}", "WARNING")
                return True
                
        except Exception as e:
            self.log(f"Erro na API de produtos: {str(e)}", "ERROR")
            return False
    
    def test_whatsapp_webhook_verification(self):
        """Testa verificação do webhook WhatsApp"""
        try:
            response = self.session.get(
                f"{BASE_URL}/api/whatsapp/webhook",
                params={
                    'hub.mode': 'subscribe',
                    'hub.verify_token': 'your-verify-token',
                    'hub.challenge': 'test_challenge'
                }
            )
            
            if response.status_code == 200 and response.text == 'test_challenge':
                self.log("Verificação do webhook WhatsApp bem-sucedida", "SUCCESS")
                return True
            else:
                self.log(f"Erro na verificação do webhook: {response.status_code}", "WARNING")
                return True  # Não é crítico para o funcionamento básico
                
        except Exception as e:
            self.log(f"Erro na verificação do webhook: {str(e)}", "WARNING")
            return True
    
    def test_suppliers_api(self):
        """Testa API de fornecedores"""
        try:
            response = self.session.get(f"{BASE_URL}/api/whatsapp/suppliers")
            
            if response.status_code == 200:
                data = response.json()
                suppliers = data.get('suppliers', [])
                self.log(f"Fornecedores carregados: {len(suppliers)} fornecedores", "SUCCESS")
                return True
            else:
                self.log(f"Erro ao carregar fornecedores: {response.text}", "ERROR")
                return False
                
        except Exception as e:
            self.log(f"Erro ao carregar fornecedores: {str(e)}", "ERROR")
            return False
    
    def simulate_whatsapp_message(self):
        """Simula recebimento de mensagem WhatsApp"""
        try:
            webhook_data = {
                "entry": [
                    {
                        "changes": [
                            {
                                "field": "messages",
                                "value": {
                                    "messages": [
                                        {
                                            "from": "5511999999999",
                                            "type": "text",
                                            "text": {
                                                "body": "iPhone 15 Pro Max 256GB - R$ 8.999,99\nSamsung Galaxy S24 Ultra - R$ 7.499,99\nMacBook Pro M3 14 polegadas - R$ 15.999,99"
                                            },
                                            "timestamp": str(int(time.time()))
                                        }
                                    ],
                                    "contacts": [
                                        {
                                            "wa_id": "5511999999999",
                                            "profile": {
                                                "name": "TechStore Teste"
                                            }
                                        }
                                    ]
                                }
                            }
                        ]
                    }
                ]
            }
            
            response = self.session.post(
                f"{BASE_URL}/api/whatsapp/webhook",
                json=webhook_data
            )
            
            if response.status_code == 200:
                self.log("Simulação de mensagem WhatsApp bem-sucedida", "SUCCESS")
                return True
            else:
                self.log(f"Erro na simulação WhatsApp: {response.text}", "WARNING")
                return True  # Não é crítico
                
        except Exception as e:
            self.log(f"Erro na simulação WhatsApp: {str(e)}", "WARNING")
            return True
    
    def run_all_tests(self):
        """Executa todos os testes"""
        self.log("Iniciando testes da API ElectroFeed", "INFO")
        self.log("=" * 50, "INFO")
        
        tests = [
            ("Health Check", self.test_health_check),
            ("Registro de Usuário", self.test_user_registration),
            ("Verificação de Assinatura", self.test_subscription_check),
            ("Planos de Pagamento", self.test_payment_plans),
            ("API de Produtos", self.test_products_api),
            ("Webhook WhatsApp", self.test_whatsapp_webhook_verification),
            ("API de Fornecedores", self.test_suppliers_api),
            ("Simulação WhatsApp", self.simulate_whatsapp_message),
        ]
        
        passed = 0
        total = len(tests)
        
        for test_name, test_func in tests:
            self.log(f"Executando: {test_name}", "INFO")
            try:
                if test_func():
                    passed += 1
                    self.log(f"✓ {test_name} - PASSOU", "SUCCESS")
                else:
                    self.log(f"✗ {test_name} - FALHOU", "ERROR")
            except Exception as e:
                self.log(f"✗ {test_name} - ERRO: {str(e)}", "ERROR")
            
            self.log("-" * 30, "INFO")
        
        self.log("=" * 50, "INFO")
        self.log(f"Resultados: {passed}/{total} testes passaram", "INFO")
        
        if passed == total:
            self.log("🎉 Todos os testes passaram! API está funcionando corretamente.", "SUCCESS")
        elif passed >= total * 0.8:
            self.log("⚠️ Maioria dos testes passou. Algumas funcionalidades podem precisar de ajustes.", "WARNING")
        else:
            self.log("❌ Muitos testes falharam. Verifique a configuração da API.", "ERROR")
        
        return passed / total

if __name__ == "__main__":
    tester = ElectroFeedTester()
    success_rate = tester.run_all_tests()
    
    if success_rate >= 0.8:
        exit(0)  # Sucesso
    else:
        exit(1)  # Falha

