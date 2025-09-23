import { useState, FormEvent, ChangeEvent } from 'react';

// Importando nossos novos componentes Shadcn UI
import { Button } from "../../projeto-salve-vite/src/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "../../projeto-salve-vite/src/components/ui/card";
import { Input } from "../../projeto-salve-vite/src/components/ui/input";
import { Label } from "../../projeto-salve-vite/src/components/ui/label";

function App() {
  // Estado para controlar a tela (simulando navegação)
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  
  // Estado para o formulário de login
  const [email, setEmail] = useState<string>('admin');
  const [password, setPassword] = useState<string>('adminpassword123');
  const [error, setError] = useState<string | null>(null);

  const handleLogin = async (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    setError(null);
    
    try {
      // Conectando ao backend REAL que já construímos
      const response = await fetch('http://127.0.0.1:5001/api/auth/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username: email, password: password }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.message || 'Falha ao fazer login.');
      }
      
      localStorage.setItem('salve-token', data.token);
      console.log('Login bem-sucedido!');
      setIsLoggedIn(true); // Muda para a tela de dashboard

    } catch (err: any) {
      console.error("Erro no login:", err.message);
      setError(err.message);
    }
  };

  // Se o usuário estiver logado, mostra uma tela de boas-vindas
  if (isLoggedIn) {
    return (
      <div className="p-8 bg-background text-foreground min-h-screen">
        <div className="flex justify-between items-center mb-6">
          <h1 className="text-3xl font-bold">Dashboard SALVE</h1>
          <Button variant="destructive" onClick={() => setIsLoggedIn(false)}>Sair</Button>
        </div>
        <p>Bem-vindo, Gestor! Área do dashboard principal.</p>
        {/* Aqui entrarão os gráficos e outros componentes do dashboard */}
      </div>
    )
  }

  // Se não estiver logado, mostra a tela de login
  return (
    <div className="flex items-center justify-center min-h-screen bg-background">
      <Card className="w-full max-w-sm">
        <CardHeader>
          <CardTitle className="text-2xl">Plataforma SALVE</CardTitle>
          <CardDescription>
            Acesse sua conta para continuar.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleLogin} className="space-y-4">
            <div className="space-y-2">
              <Label htmlFor="email">Usuário</Label>
              <Input 
                id="email" 
                type="text" 
                placeholder="admin" 
                required 
                value={email}
                onChange={(e: ChangeEvent<HTMLInputElement>) => setEmail(e.target.value)}
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="password">Senha</Label>
              <Input 
                id="password" 
                type="password" 
                required 
                placeholder="••••••••"
                value={password}
                onChange={(e: ChangeEvent<HTMLInputElement>) => setPassword(e.target.value)}
              />
            </div>
            
            {error && <p className="text-sm text-center text-destructive">{error}</p>}
            
            <Button type="submit" className="w-full">
              Entrar
            </Button>
          </form>
          <div className="mt-4 text-center text-sm">
            Não tem uma conta?{" "}
            <a href="#" className="underline"> {/* No futuro, link para /cadastro */}
              Cadastre-se
            </a>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}

export default App