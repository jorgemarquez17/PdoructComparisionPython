#!/bin/bash
# ============================================
# Product Comparison API - Script de Inicio
# ============================================

set -e

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "${GREEN}"
echo "=================================================="
echo "  Product Comparison API - Python FastAPI"
echo "  Arquitectura Hexagonal + Micro-Kernel"
echo "=================================================="
echo -e "${NC}"

# Verificar Docker
if ! command -v docker &> /dev/null; then
    echo -e "${RED}Error: Docker no está instalado${NC}"
    exit 1
fi

# Menú de opciones
echo "Seleccione una opción:"
echo "1) Iniciar TODO con Docker (MySQL + API)"
echo "2) Solo iniciar MySQL con Docker"
echo "3) Iniciar API local (requiere MySQL corriendo)"
echo "4) Detener todos los contenedores"
echo "5) Ver logs"
echo ""
read -p "Opción: " option

case $option in
    1)
        echo -e "${YELLOW}Iniciando MySQL + API con Docker...${NC}"
        docker-compose up --build -d
        echo ""
        echo -e "${GREEN}Servicios iniciados:${NC}"
        echo "  API:     http://localhost:8000"
        echo "  Swagger: http://localhost:8000/docs"
        echo "  ReDoc:   http://localhost:8000/redoc"
        echo "  Adminer: http://localhost:8081"
        echo "  MySQL:   localhost:3306"
        ;;
    2)
        echo -e "${YELLOW}Iniciando solo MySQL...${NC}"
        docker-compose up -d mysql-db adminer
        echo ""
        echo -e "${GREEN}MySQL disponible en localhost:3306${NC}"
        echo "Adminer: http://localhost:8081"
        ;;
    3)
        echo -e "${YELLOW}Iniciando API localmente...${NC}"
        if [ ! -d ".venv" ]; then
            echo "Creando entorno virtual..."
            python3.11 -m venv .venv
        fi
        source .venv/bin/activate
        pip install -r requirements.txt --quiet
        echo ""
        echo -e "${GREEN}Iniciando servidor...${NC}"
        uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
        ;;
    4)
        echo -e "${YELLOW}Deteniendo contenedores...${NC}"
        docker-compose down
        echo -e "${GREEN}Contenedores detenidos${NC}"
        ;;
    5)
        docker-compose logs -f
        ;;
    *)
        echo -e "${RED}Opción inválida${NC}"
        exit 1
        ;;
esac
