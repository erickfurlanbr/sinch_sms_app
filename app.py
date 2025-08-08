from flask import Flask, render_template, request, redirect, url_for, session
import requests
import json
import os

app = Flask(__name__)
app.secret_key = 'super_secret_key'  # Chave secreta para sessões (mude para algo aleatório em produção)

@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        # Aceita qualquer login e senha
        username = request.form['username']
        password = request.form['password']
        if username and password:  # Só checa se não estão vazios
            session['logged_in'] = True
            return redirect(url_for('home'))
    return render_template('login.html')

@app.route('/home', methods=['GET', 'POST'])
def home():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
    
    message = None
    if request.method == 'POST':
        # Obtém as credenciais e dados do formulário
        service_plan_id = request.form['service_plan_id']
        api_token = request.form['api_token']
        sinch_number = request.form['sinch_number']
        region = request.form['region']
        to_number = request.form['to_number']
        sms_message = request.form['sms_message']
        
        # Valida o número de destino
        if not to_number.startswith('+'):
            to_number = '+' + to_number.strip()
        
        # Monta a URL da API
        url = f"https://{region}.sms.api.sinch.com/xms/v1/{service_plan_id}/batches"
        
        payload = {
            "from": sinch_number,
            "to": [to_number],
            "body": sms_message
        }
        
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_token}"
        }
        
        try:
            response = requests.post(url, json=payload, headers=headers)
            if response.status_code == 201:
                message = "SMS enviado com sucesso!"
            else:
                message = f"Erro ao enviar: Código HTTP {response.status_code} - {response.text}"
        except requests.exceptions.RequestException as e:
            message = f"Erro na conexão com a API: {str(e)}"
    
    return render_template('home.html', message=message)

@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)