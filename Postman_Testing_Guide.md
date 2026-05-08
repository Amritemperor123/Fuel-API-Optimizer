To test this project using Postman, follow these steps:

## Prerequisites

1.  **Postman Installed:** Ensure you have Postman installed on your system. If not, download it from [https://www.postman.com/downloads/](https://www.postman.com/downloads/).
2.  **Project Running:** Make sure your `fuel-route-optimizer` project is running using Docker Compose. If not, follow the "Setup and Running the Project (Docker Compose)" instructions in the `README.md` file. The API should be accessible at `http://localhost:8000`.

## Step-by-Step Guide to Testing with Postman

1.  **Open Postman:** Launch the Postman application.

2.  **Create a New Request:**
    *   Click on the `+` button to open a new request tab.
    *   Alternatively, click `File > New > HTTP Request`.

3.  **Configure the Request:**

    *   **Method:** Select `POST` from the dropdown menu (usually defaults to GET).
    *   **Request URL:** Enter the API endpoint URL:
        ```
        http://localhost:8000/api/optimize-route/
        ```

    *   **Headers:**
        *   Go to the `Headers` tab.
        *   Add a new header with:
            *   **Key:** `Content-Type`
            *   **Value:** `application/json`

    *   **Body:**
        *   Go to the `Body` tab.
        *   Select the `raw` radio button.
        *   Select `JSON` from the dropdown menu (usually defaults to Text).
        *   Enter the following JSON request body. You can change `start` and `destination` to any valid US city/state combinations.
            ```json
            {
              "start": "Dallas, TX",
              "destination": "Phoenix, AZ"
            }
            ```

4.  **Send the Request:**
    *   Click the blue `Send` button.

5.  **Review the Response:**
    *   Postman will display the API response in the lower panel.

    *   **Expected Success Response (Status: 200 OK):**
        You should see a JSON object similar to this:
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
            "coordinates": [
              [-96.7970, 32.7767],
              [-97.0, 32.8],
              // ... more coordinates
            ]
          }
        }
        ```
        *Note: The actual values for distance, cost, duration, and fuel stops will vary based on your `fuel-prices.csv` data and the specific `start`/`destination` provided.*

    *   **Expected Error Responses (Status: 400 Bad Request):**
        If there's an issue with the input or routing, you might receive errors like:
        ```json
        {
          "error": "Invalid start or destination location"
        }
        ```
        or
        ```json
        {
          "error": "No valid route found"
        }
        ```
        or
        ```json
        {
          "error": "No reachable fuel stops found (gap too large)."
        }
        ```

This guide should help you effectively test the `fuel-route-optimizer` API using Postman.