# Fuel Route Optimizer API

A production-oriented Django REST API that calculates the most cost-effective fuel stops for long-haul trucking routes within the United States.

## Features

-   Calculates optimal fuel stops.
-   Estimates total trip fuel cost.
-   Provides route geometry for map visualization.
-   Estimates distance and duration of the route.

## Architecture Overview

The system is designed with a service-oriented architecture, leveraging Django REST Framework for the API layer and various services for specific functionalities like geocoding, routing, and optimization.

```text
Client Request
    ↓
Django REST API
    ↓
Geocode Start/End
    ↓
OSRM Route API
    ↓
Get Route Geometry
    ↓
Build Route Corridor
    ↓
Query Nearby Truck Stops
    ↓
Fuel Optimization Engine
    ↓
Return Optimized Route Response
```

## Tech Stack

**Backend:**
- Python 3.12+
- Django 5+
- Django REST Framework

**Database:**
- PostgreSQL
- PostGIS

**Geospatial Utilities:**
- GeoDjango
- Shapely
- Geopy
- Polyline

**Routing:**
- OSRM API

**Geocoding:**
- Nominatim (OpenStreetMap)

**Caching:**
- Redis

## Project Structure & Modules

The core application logic resides within the `fuel_route_optimizer/` directory.

-   **`fuel_route_optimizer/api/`**
    -   `serializers.py`: Defines data serialization for API requests and responses, ensuring data integrity and proper formatting.
    -   `views.py`: Contains the `OptimizeRouteView`, an API endpoint that orchestrates the geocoding, routing, spatial querying, and optimization services. It also handles request validation, caching, and error responses.
    -   `urls.py`: Maps URL patterns to API views, exposing the `/api/optimize-route/` endpoint.

-   **`fuel_route_optimizer/apps/fuel/`**
    -   `models.py`: Defines the `TruckStop` Django model, including geographical fields (`latitude`, `longitude`, `location`) and a spatial index for efficient queries.
    -   `management/commands/`
        -   `import_fuel_data.py`: A Django management command to import truck stop and fuel price data from a CSV file into the database. Handles basic validation and avoids duplicates.
        -   `geocode_truckstops.py`: A Django management command to pre-geocode truck stops that lack coordinates using the Nominatim service, storing the results and utilizing caching to respect API rate limits.

-   **`fuel_route_optimizer/config/`**
    -   `settings.py`: Django project settings, including configurations for installed apps, database (PostgreSQL with PostGIS), caching (Redis), and environment variables.
    -   `urls.py`: The main URL configuration for the Django project, including API routes.

-   **`fuel_route_optimizer/services/`**
    -   `corridor_service.py`: Provides logic to create a spatial corridor around a given route geometry and query for `TruckStop` instances within that corridor. It calculates the distance of each stop from the route start.
    -   `fuel_cost_service.py`: Defines vehicle parameters (MPG, max range, max capacity) and utility methods for calculating fuel needed and fuel cost.
    -   `geocoder_service.py`: Handles geocoding addresses to geographical coordinates using Nominatim, incorporating Redis-based caching to minimize external API calls.
    -   `optimization_service.py`: Implements the core fuel optimization algorithm. It determines the cheapest reachable fuel stops along a route, calculates fuel purchases, and estimates total fuel cost.
    -   `osrm_service.py`: Interfaces with the OSRM API to generate driving routes, parsing distance, duration, and GeoJSON route geometry from the API response.

-   **Root Directory Files:**
    -   `docker-compose.yml`: Defines the multi-container Docker environment, including services for the PostgreSQL database (with PostGIS), Redis cache, and the Django API application.
    -   `Dockerfile`: Specifies how the Django API application Docker image is built, including Python environment setup, system dependencies for geospatial libraries, and Python package installations.
    -   `requirements.txt`: Lists all Python dependencies required by the project.
    -   `fuel-prices.csv`: (Example) A CSV file containing truck stop and fuel price data, used by the `import_fuel_data` command.
    -   `manage.py`: Django's command-line utility for administrative tasks.

## API Endpoints

### Optimize Route

Calculates the optimal fuel stops and total cost for a given route.

-   **Endpoint:** `POST /api/optimize-route/`
-   **Request Body:**
    ```json
    {
      "start": "Dallas, TX",
      "destination": "Phoenix, AZ"
    }
    ```
-   **Response Body:**
    ```json
    {
      "distance_miles": 1065.0,
      "estimated_total_fuel_cost": 423.11,
      "estimated_duration_hours": 16.0,
      "fuel_stops": [
        {
          "truckstop_name": "Pilot Travel Center",
          "city": "Abilene",
          "state": "TX",
          "price_per_gallon": 3.89,
          "distance_from_start": 410.0,
          "fuel_gallons": 32.0
        }
      ],
      "route_geometry": {
        "type": "LineString",
        "coordinates": [[-96.7970, 32.7767], [-97.0, 32.8], ...]
      }
    }
    ```

## Setup and Running the Project (Docker Compose)

The easiest way to set up and run the project is using Docker Compose.

1.  **Clone the repository:**
    ```bash
    git clone <repository_url>
    cd fuel-route-optimizer
    ```

2.  **Create a `.env` file:**
    Create a file named `.env` in the `fuel_route_optimizer/` directory (where `manage.py` is located) with the following content. Adjust values as needed.
    ```env
    DEBUG=True
    SECRET_KEY=your_secret_key_here # IMPORTANT: Change this in production!
    POSTGRES_DB=fuel_optimizer
    POSTGRES_USER=postgres
    POSTGRES_PASSWORD=password
    POSTGRES_HOST=db
    POSTGRES_PORT=5432
    REDIS_URL=redis://redis:6379/1
    ```

3.  **Build and run services with Docker Compose:**
    ```bash
    docker-compose up --build -d
    ```
    This command will build the Docker images, create the containers, and start them in detached mode.

4.  **Run Database Migrations:**
    Once the services are up, apply the Django database migrations.
    ```bash
    docker-compose exec api python manage.py migrate
    ```

5.  **Import Fuel Data:**
    Import the initial fuel price data from `fuel-prices.csv`. Make sure `fuel-prices.csv` is in the project's root directory or adjust the path.
    ```bash
    docker-compose exec api python manage.py import_fuel_data fuel-prices.csv
    ```

6.  **Geocode Truck Stops:**
    Pre-geocode the truck stops to populate their latitude/longitude and spatial `PointField`.
    ```bash
    docker-compose exec api python manage.py geocode_truckstops
    ```

7.  **Access the API:**
    The API should now be running and accessible at `http://localhost:8000/api/optimize-route/`.

## Testing

The project incorporates a testing strategy with both unit and integration tests.

-   **Unit Tests:**
    Focus on individual components like `GeocoderService`, `OSRMService`, `OptimizationService`, `CSV importer`, and `CorridorService`.
-   **Integration Tests:**
    Verify the full API flow, database interactions, and the accuracy of the route optimization algorithm.

To run tests (assuming you are in the `fuel_route_optimizer` directory within the container or a local virtual environment):

```bash
docker-compose exec api python manage.py test apps.fuel # Example: test specific app
```
Or to run all tests:
```bash
docker-compose exec api python manage.py test
```

## Stopping the Project

To stop and remove the Docker containers, networks, and volumes:
```bash
docker-compose down -v
```