# Quantum FLAMES API Documentation

The backend service is built using FastAPI. It exposes a health check endpoint and the main quantum execution endpoint.

---

## Base URL
The default local backend port is `8000`:
```
http://localhost:8000
```

---

## Endpoints

### 1. Health Check
Checks if the backend API is up and running.

* **URL**: `/health`
* **Method**: `GET`
* **Auth Required**: No
* **Success Response**:
  * **Code**: `200 OK`
  * **Content**:
    ```json
    {
      "status": "ok"
    }
    ```

---

### 2. Run Quantum FLAMES
Executes the quantum pipeline for two names and returns the resulting relationship tier and probability statistics.

* **URL**: `/flames`
* **Method**: `POST`
* **Auth Required**: No
* **Headers**:
  * `Content-Type: application/json`
* **Request Body**:
  * A JSON object containing the names to compare:
  ```json
  {
    "name1": "Alice",
    "name2": "Bob"
  }
  ```
  * **Constraints**:
    * `name1` and `name2` must contain only alphabetic characters and spaces.
    * Both names must be between 1 and 100 characters in length (after stripping).

* **Success Response**:
  * **Code**: `200 OK`
  * **Content**:
    ```json
    {
      "tier": "Passers-by",
      "score_pct": 20.38,
      "distribution": {
        "00": 4120,
        "01": 1980,
        "10": 1890,
        "11": 202
      },
      "shots": 8192
    }
    ```
    * **Fields**:
      * `tier`: The resulting relationship category label. One of:
        * `"Arch Nemesis"`
        * `"Enemies"`
        * `"Passers-by"`
        * `"Close Friends"`
        * `"Has a Chance"`
        * `"Lovers"`
        * `"Soulmates"`
        * `"God's Plan"`
      * `score_pct`: The calculated compatibility score as a percentage float rounded to 2 decimal places.
      * `distribution`: The mapping of measured basis states (`00`, `01`, `10`, `11`) to their raw count out of the total shots.
      * `shots`: The fixed number of circuit execution measurements (8192).

* **Error Responses**:
  * **Code**: `422 Unprocessable Entity`
    * Content contains validation details (e.g. if names contain invalid characters or are empty).
    * Example:
      ```json
      {
        "detail": [
          {
            "loc": ["body", "name1"],
            "msg": "Value error, Name must contain only letters and spaces.",
            "type": "value_error"
          }
        ]
      }
      ```
  * **Code**: `503 Service Unavailable`
    * Returned if the quantum executor fails (e.g. backend offline, API token invalid, or QPU job times out).
    * Example:
      ```json
      {
        "detail": {
          "error": "Quantum backend unavailable",
          "detail": "IBM Quantum job did not complete successfully. Status: ERROR. Job ID: cjxabc123"
        }
      }
      ```
