#!/bin/bash

echo "🚀 Démarrage de l'application Flask CRUD..."

# Créer le dossier data s'il n'existe pas
mkdir -p data

# Construire et démarrer les conteneurs
echo "📦 Construction de l'image Docker..."
docker-compose build

echo "🟢 Démarrage des conteneurs..."
docker-compose up -d

echo "⏳ Attente du démarrage de l'application..."
sleep 5

# Vérifier que l'application fonctionne
echo "🔍 Vérification de la santé de l'application..."
if curl -f http://localhost:5000/health > /dev/null 2>&1; then
    echo "✅ Application démarrée avec succès!"
    echo "🌐 Accédez à votre application sur: http://localhost:5000"
    echo "📊 Interface d'administration: http://localhost:5000"
    echo ""
    echo "📋 Commandes utiles:"
    echo "  - Voir les logs: docker-compose logs -f"
    echo "  - Arrêter: docker-compose down"
    echo "  - Redémarrer: docker-compose restart"
else
    echo "❌ Erreur lors du démarrage de l'application"
    echo "📝 Vérifiez les logs avec: docker-compose logs"
fi