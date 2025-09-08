from flask import Flask, request, jsonify, render_template_string
import sqlite3
import os
from datetime import datetime

app = Flask(__name__)

# Configuration de la base de données
DATABASE = 'employees.db'

def init_db():
    """Initialise la base de données"""
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS employees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT NOT NULL,
            prenom TEXT NOT NULL,
            numero_matricule TEXT UNIQUE NOT NULL,
            email TEXT,
            poste TEXT,
            date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def get_db_connection():
    """Établit une connexion à la base de données"""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

# Page d'accueil avec interface simple
@app.route('/')
def index():
    return render_template_string('''
    <!DOCTYPE html>
    <html lang="fr">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Gestion Employés - CRUD</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 20px; background-color: #f5f5f5; }
            .container { max-width: 1200px; margin: 0 auto; background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
            .form-group { margin-bottom: 15px; }
            label { display: block; margin-bottom: 5px; font-weight: bold; }
            input, select { width: 100%; padding: 8px; border: 1px solid #ddd; border-radius: 4px; box-sizing: border-box; }
            button { background: #007bff; color: white; padding: 10px 15px; border: none; border-radius: 4px; cursor: pointer; margin-right: 5px; }
            button:hover { background: #0056b3; }
            .btn-danger { background: #dc3545; }
            .btn-danger:hover { background: #c82333; }
            .btn-warning { background: #ffc107; color: black; }
            .btn-warning:hover { background: #e0a800; }
            table { width: 100%; border-collapse: collapse; margin-top: 20px; }
            th, td { padding: 12px; text-align: left; border-bottom: 1px solid #ddd; }
            th { background-color: #f8f9fa; }
            .message { padding: 10px; margin: 10px 0; border-radius: 4px; }
            .success { background: #d4edda; color: #155724; border: 1px solid #c3e6cb; }
            .error { background: #f8d7da; color: #721c24; border: 1px solid #f5c6cb; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🏢 Liste de nos groups</h1>
            <div id="message"></div>
            
            <h2>➕ Ajouter Les membre de Membres</h2>
            <form id="employeeForm">
                <div class="form-group">
                    <label for="nom">Nom:</label>
                    <input type="text" id="nom" name="nom" required>
                </div>
                <div class="form-group">
                    <label for="prenom">Prénom:</label>
                    <input type="text" id="prenom" name="prenom" required>
                </div>
                <div class="form-group">
                    <label for="numero_matricule">Numéro Matricule:</label>
                    <input type="text" id="numero_matricule" name="numero_matricule" required>
                </div>
                <div class="form-group">
                    <label for="email">Email:</label>
                    <input type="email" id="email" name="email">
                </div>
                <div class="form-group">
                    <label for="poste">Parcours:</label>
                    <input type="text" id="poste" name="poste">
                </div>
                <button type="submit">Ajouter</button>
                <button type="button" onclick="resetForm()">Annuler</button>
            </form>

            <h2>📋 Liste des employés</h2>
            <button onclick="loadEmployees()" style="margin-bottom: 15px;">🔄 Actualiser</button>
            <table id="employeesTable">
                <thead>
                    <tr>
                        <th>ID</th>
                        <th>Nom</th>
                        <th>Prénom</th>
                        <th>Matricule</th>
                        <th>Email</th>
                        <th>Parcours</th>
                        <th>Date création</th>
                        <th>Actions</th>
                    </tr>
                </thead>
                <tbody></tbody>
            </table>
        </div>

        <script>
            let editingId = null;

            // Charger les employés au chargement de la page
            document.addEventListener('DOMContentLoaded', loadEmployees);

            // Gestion du formulaire
            document.getElementById('employeeForm').addEventListener('submit', function(e) {
                e.preventDefault();
                
                const formData = {
                    nom: document.getElementById('nom').value,
                    prenom: document.getElementById('prenom').value,
                    numero_matricule: document.getElementById('numero_matricule').value,
                    email: document.getElementById('email').value,
                    poste: document.getElementById('poste').value
                };

                const url = editingId ? `/employees/${editingId}` : '/employees';
                const method = editingId ? 'PUT' : 'POST';

                fetch(url, {
                    method: method,
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify(formData)
                })
                .then(response => response.json())
                .then(data => {
                    if (data.error) {
                        showMessage(data.error, 'error');
                    } else {
                        showMessage(data.message, 'success');
                        resetForm();
                        loadEmployees();
                    }
                })
                .catch(error => {
                    showMessage('Erreur: ' + error.message, 'error');
                });
            });

            function loadEmployees() {
                fetch('/employees')
                .then(response => response.json())
                .then(employees => {
                    const tbody = document.querySelector('#employeesTable tbody');
                    tbody.innerHTML = '';
                    
                    employees.forEach(emp => {
                        const row = `
                            <tr>
                                <td>${emp.id}</td>
                                <td>${emp.nom}</td>
                                <td>${emp.prenom}</td>
                                <td>${emp.numero_matricule}</td>
                                <td>${emp.email || '-'}</td>
                                <td>${emp.poste || '-'}</td>
                                <td>${new Date(emp.date_creation).toLocaleDateString()}</td>
                                <td>
                                    <button class="btn-warning" onclick="editEmployee(${emp.id})">✏️ Modifier</button>
                                    <button class="btn-danger" onclick="deleteEmployee(${emp.id})">🗑️ Supprimer</button>
                                </td>
                            </tr>
                        `;
                        tbody.innerHTML += row;
                    });
                })
                .catch(error => {
                    showMessage('Erreur lors du chargement: ' + error.message, 'error');
                });
            }

            function editEmployee(id) {
                fetch(`/employees/${id}`)
                .then(response => response.json())
                .then(emp => {
                    document.getElementById('nom').value = emp.nom;
                    document.getElementById('prenom').value = emp.prenom;
                    document.getElementById('numero_matricule').value = emp.numero_matricule;
                    document.getElementById('email').value = emp.email || '';
                    document.getElementById('poste').value = emp.poste || '';
                    editingId = id;
                    
                    document.querySelector('button[type="submit"]').textContent = 'Modifier';
                    showMessage('Mode modification activé', 'success');
                });
            }

            function deleteEmployee(id) {
                if (confirm('Êtes-vous sûr de vouloir supprimer cet employé ?')) {
                    fetch(`/employees/${id}`, {
                        method: 'DELETE'
                    })
                    .then(response => response.json())
                    .then(data => {
                        showMessage(data.message, 'success');
                        loadEmployees();
                    })
                    .catch(error => {
                        showMessage('Erreur lors de la suppression: ' + error.message, 'error');
                    });
                }
            }

            function resetForm() {
                document.getElementById('employeeForm').reset();
                editingId = null;
                document.querySelector('button[type="submit"]').textContent = 'Ajouter';
                showMessage('Formulaire réinitialisé', 'success');
            }

            function showMessage(message, type) {
                const messageDiv = document.getElementById('message');
                messageDiv.innerHTML = `<div class="message ${type}">${message}</div>`;
                setTimeout(() => {
                    messageDiv.innerHTML = '';
                }, 5000);
            }
        </script>
    </body>
    </html>
    ''')

# API Routes pour CRUD

# CREATE - Créer un nouvel employé
@app.route('/employees', methods=['POST'])
def create_employee():
    try:
        data = request.get_json()
        
        # Validation des données
        if not data.get('nom') or not data.get('prenom') or not data.get('numero_matricule'):
            return jsonify({'error': 'Nom, prénom et numéro matricule sont obligatoires'}), 400
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO employees (nom, prenom, numero_matricule, email, poste)
            VALUES (?, ?, ?, ?, ?)
        ''', (data['nom'], data['prenom'], data['numero_matricule'], 
              data.get('email', ''), data.get('poste', '')))
        
        conn.commit()
        conn.close()
        
        return jsonify({'message': 'Employé créé avec succès'}), 201
        
    except sqlite3.IntegrityError:
        return jsonify({'error': 'Ce numéro matricule existe déjà'}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# READ - Lire tous les employés
@app.route('/employees', methods=['GET'])
def get_employees():
    try:
        conn = get_db_connection()
        employees = conn.execute('SELECT * FROM employees ORDER BY date_creation DESC').fetchall()
        conn.close()
        
        return jsonify([dict(emp) for emp in employees])
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# READ - Lire un employé spécifique
@app.route('/employees/<int:emp_id>', methods=['GET'])
def get_employee(emp_id):
    try:
        conn = get_db_connection()
        employee = conn.execute('SELECT * FROM employees WHERE id = ?', (emp_id,)).fetchone()
        conn.close()
        
        if employee:
            return jsonify(dict(employee))
        else:
            return jsonify({'error': 'Employé non trouvé'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# UPDATE - Mettre à jour un employé
@app.route('/employees/<int:emp_id>', methods=['PUT'])
def update_employee(emp_id):
    try:
        data = request.get_json()
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Vérifier si l'employé existe
        existing = cursor.execute('SELECT id FROM employees WHERE id = ?', (emp_id,)).fetchone()
        if not existing:
            conn.close()
            return jsonify({'error': 'Employé non trouvé'}), 404
        
        cursor.execute('''
            UPDATE employees 
            SET nom = ?, prenom = ?, numero_matricule = ?, email = ?, poste = ?
            WHERE id = ?
        ''', (data.get('nom'), data.get('prenom'), data.get('numero_matricule'),
              data.get('email', ''), data.get('poste', ''), emp_id))
        
        conn.commit()
        conn.close()
        
        return jsonify({'message': 'Employé mis à jour avec succès'})
        
    except sqlite3.IntegrityError:
        return jsonify({'error': 'Ce numéro matricule existe déjà'}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# DELETE - Supprimer un employé
@app.route('/employees/<int:emp_id>', methods=['DELETE'])
def delete_employee(emp_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Vérifier si l'employé existe
        existing = cursor.execute('SELECT id FROM employees WHERE id = ?', (emp_id,)).fetchone()
        if not existing:
            conn.close()
            return jsonify({'error': 'Employé non trouvé'}), 404
        
        cursor.execute('DELETE FROM employees WHERE id = ?', (emp_id,))
        conn.commit()
        conn.close()
        
        return jsonify({'message': 'Employé supprimé avec succès'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# Route de santé pour vérifier que l'app fonctionne
@app.route('/health')
def health_check():
    return jsonify({'status': 'OK', 'message': 'Application Flask CRUD fonctionne'})

if __name__ == '__main__':
    # Initialiser la base de données
    init_db()
    
    # Lancer l'application
    app.run(host='0.0.0.0', port=5000, debug=True)