import React, { useState, useEffect } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { paymentAPI } from '../lib/api';
import { useAuth } from '../contexts/AuthContext';
import { loadStripe } from '@stripe/stripe-js';
import { 
  Check, 
  Crown, 
  Calendar, 
  CreditCard, 
  Loader2,
  AlertCircle,
  Star,
  Zap
} from 'lucide-react';

// Configuração do Stripe (substitua pela sua chave pública)
const stripePromise = loadStripe('pk_test_your_stripe_publishable_key_here');

const Subscription = () => {
  const { user, updateUser } = useAuth();
  const [plans, setPlans] = useState([]);
  const [subscriptionStatus, setSubscriptionStatus] = useState(null);
  const [loading, setLoading] = useState(true);
  const [processingPayment, setProcessingPayment] = useState(false);
  const [selectedPlan, setSelectedPlan] = useState(null);
  const [error, setError] = useState('');

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [plansResponse, statusResponse] = await Promise.all([
        paymentAPI.getPlans(),
        paymentAPI.getSubscriptionStatus()
      ]);

      setPlans(plansResponse.data.plans);
      setSubscriptionStatus(statusResponse.data);
    } catch (error) {
      setError('Erro ao carregar informações de assinatura');
    } finally {
      setLoading(false);
    }
  };

  const handleSubscribe = async (planId) => {
    setProcessingPayment(true);
    setSelectedPlan(planId);
    setError('');

    try {
      // Cria Payment Intent
      const response = await paymentAPI.createPaymentIntent({ plan_type: planId });
      const { client_secret } = response.data;

      const stripe = await stripePromise;
      
      // Simula confirmação de pagamento (em produção, use Stripe Elements)
      const { error: stripeError } = await stripe.confirmCardPayment(client_secret, {
        payment_method: {
          card: {
            // Em produção, use Stripe Elements para capturar dados do cartão
            number: '4242424242424242',
            exp_month: 12,
            exp_year: 2025,
            cvc: '123',
          },
          billing_details: {
            name: user.name,
            email: user.email,
          },
        },
      });

      if (stripeError) {
        setError(stripeError.message);
        return;
      }

      // Confirma pagamento no backend
      const confirmResponse = await paymentAPI.confirmPayment({
        payment_intent_id: client_secret.split('_secret_')[0]
      });

      // Atualiza dados do usuário
      updateUser(confirmResponse.data.user);
      await loadData();

    } catch (error) {
      setError(error.response?.data?.error || 'Erro ao processar pagamento');
    } finally {
      setProcessingPayment(false);
      setSelectedPlan(null);
    }
  };

  const handleCancelSubscription = async () => {
    try {
      await paymentAPI.cancelSubscription();
      await loadData();
    } catch (error) {
      setError('Erro ao cancelar assinatura');
    }
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString('pt-BR');
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto space-y-8">
      {/* Header */}
      <div className="text-center">
        <h1 className="text-3xl font-bold text-gray-900">
          Planos de Assinatura
        </h1>
        <p className="text-gray-600 mt-2">
          Escolha o plano ideal para acessar ofertas exclusivas de eletrônicos
        </p>
      </div>

      {error && (
        <Alert variant="destructive">
          <AlertCircle className="h-4 w-4" />
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      )}

      {/* Status da Assinatura Atual */}
      {subscriptionStatus?.has_active_subscription && (
        <Card className="border-green-200 bg-green-50">
          <CardHeader>
            <div className="flex items-center space-x-2">
              <Crown className="h-5 w-5 text-green-600" />
              <CardTitle className="text-green-800">Assinatura Ativa</CardTitle>
            </div>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div>
                <p className="text-sm text-green-600">Plano Atual</p>
                <p className="font-medium">
                  {subscriptionStatus.subscription?.plan_type === 'monthly' ? 'Mensal' : 'Anual'}
                </p>
              </div>
              <div>
                <p className="text-sm text-green-600">Válido até</p>
                <p className="font-medium">
                  {formatDate(subscriptionStatus.user.subscription_end_date)}
                </p>
              </div>
              <div>
                <p className="text-sm text-green-600">Dias restantes</p>
                <p className="font-medium">{subscriptionStatus.days_remaining} dias</p>
              </div>
            </div>
            <div className="mt-4">
              <Button
                variant="outline"
                size="sm"
                onClick={handleCancelSubscription}
                className="text-red-600 border-red-200 hover:bg-red-50"
              >
                Cancelar Assinatura
              </Button>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Planos Disponíveis */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
        {plans.map((plan) => (
          <Card 
            key={plan.id} 
            className={`relative ${plan.id === 'annual' ? 'border-blue-500 shadow-lg' : ''}`}
          >
            {plan.id === 'annual' && (
              <div className="absolute -top-3 left-1/2 transform -translate-x-1/2">
                <Badge className="bg-blue-600 text-white">
                  <Star className="h-3 w-3 mr-1" />
                  Mais Popular
                </Badge>
              </div>
            )}
            
            <CardHeader className="text-center">
              <div className="flex justify-center mb-4">
                <div className={`p-3 rounded-full ${plan.id === 'annual' ? 'bg-blue-100' : 'bg-gray-100'}`}>
                  {plan.id === 'annual' ? (
                    <Crown className={`h-8 w-8 ${plan.id === 'annual' ? 'text-blue-600' : 'text-gray-600'}`} />
                  ) : (
                    <Zap className={`h-8 w-8 ${plan.id === 'annual' ? 'text-blue-600' : 'text-gray-600'}`} />
                  )}
                </div>
              </div>
              <CardTitle className="text-2xl">{plan.name}</CardTitle>
              <div className="mt-4">
                <span className="text-4xl font-bold">{plan.price_formatted}</span>
                <span className="text-gray-600">/{plan.interval === 'month' ? 'mês' : 'ano'}</span>
              </div>
              {plan.id === 'annual' && (
                <p className="text-sm text-green-600 font-medium">
                  Economize R$ 59,89 por ano
                </p>
              )}
            </CardHeader>
            
            <CardContent>
              <div className="space-y-4">
                <div className="space-y-3">
                  <div className="flex items-center space-x-2">
                    <Check className="h-4 w-4 text-green-600" />
                    <span className="text-sm">Acesso completo ao feed de produtos</span>
                  </div>
                  <div className="flex items-center space-x-2">
                    <Check className="h-4 w-4 text-green-600" />
                    <span className="text-sm">Ofertas de fornecedores verificados</span>
                  </div>
                  <div className="flex items-center space-x-2">
                    <Check className="h-4 w-4 text-green-600" />
                    <span className="text-sm">Atualizações em tempo real</span>
                  </div>
                  <div className="flex items-center space-x-2">
                    <Check className="h-4 w-4 text-green-600" />
                    <span className="text-sm">Contato direto via WhatsApp</span>
                  </div>
                  <div className="flex items-center space-x-2">
                    <Check className="h-4 w-4 text-green-600" />
                    <span className="text-sm">Filtros avançados de busca</span>
                  </div>
                  {plan.id === 'annual' && (
                    <div className="flex items-center space-x-2">
                      <Check className="h-4 w-4 text-green-600" />
                      <span className="text-sm font-medium text-blue-600">
                        Suporte prioritário
                      </span>
                    </div>
                  )}
                </div>

                <Button
                  className={`w-full ${plan.id === 'annual' ? 'bg-blue-600 hover:bg-blue-700' : ''}`}
                  onClick={() => handleSubscribe(plan.id)}
                  disabled={processingPayment || subscriptionStatus?.has_active_subscription}
                >
                  {processingPayment && selectedPlan === plan.id ? (
                    <>
                      <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                      Processando...
                    </>
                  ) : subscriptionStatus?.has_active_subscription ? (
                    'Plano Ativo'
                  ) : (
                    <>
                      <CreditCard className="mr-2 h-4 w-4" />
                      Assinar Agora
                    </>
                  )}
                </Button>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Informações Adicionais */}
      <Card>
        <CardHeader>
          <CardTitle className="text-lg">Informações Importantes</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6 text-sm text-gray-600">
            <div>
              <h4 className="font-medium text-gray-900 mb-2">Pagamento Seguro</h4>
              <p>Todos os pagamentos são processados de forma segura através do Stripe.</p>
            </div>
            <div>
              <h4 className="font-medium text-gray-900 mb-2">Cancelamento</h4>
              <p>Você pode cancelar sua assinatura a qualquer momento. O acesso permanece até o fim do período pago.</p>
            </div>
            <div>
              <h4 className="font-medium text-gray-900 mb-2">Renovação Automática</h4>
              <p>As assinaturas são renovadas automaticamente. Você pode cancelar antes da renovação.</p>
            </div>
            <div>
              <h4 className="font-medium text-gray-900 mb-2">Suporte</h4>
              <p>Nossa equipe está disponível para ajudar com qualquer dúvida sobre sua assinatura.</p>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

export default Subscription;

