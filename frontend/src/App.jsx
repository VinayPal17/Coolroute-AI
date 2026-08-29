import { useState } from "react";
import axios from "axios";
import "./App.css";

function App() {
  const [start, setStart] = useState("-74.016484, 40.706618");
  const [end, setEnd] = useState("-74.003872, 40.717539");

  const [vehicle, setVehicle] = useState("walking");
  const [priority, setPriority] = useState("coolest");
  const [maxExtraMinutes, setMaxExtraMinutes] = useState(2);

  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");

  const findCoolRoute = async () => {
    setLoading(true);
    setError("");

    try {
      const startCoords = start
        .split(",")
        .map((value) => Number(value.trim()));

      const endCoords = end
        .split(",")
        .map((value) => Number(value.trim()));

      if (
        startCoords.length !== 2 ||
        endCoords.length !== 2 ||
        startCoords.some(Number.isNaN) ||
        endCoords.some(Number.isNaN)
      ) {
        throw new Error(
          "Coordinates must be in longitude, latitude format."
        );
      }

      const response = await axios.post(
        "/api/route",
        {
          start: startCoords,
          end: endCoords,
          vehicle,
          priority,
          max_extra_minutes: Number(maxExtraMinutes),
          departure: "2026-08-25T12:00:00",
        }
      );

      setResult(response.data);
    } catch (err) {
      console.error(err);

      if (err.response?.data?.detail) {
        setError(err.response.data.detail);
      } else {
        setError(
          err.message ||
            "Unable to connect to the CoolRoute backend."
        );
      }
    } finally {
      setLoading(false);
    }
  };

  const recommended = result?.recommended_route;
  const recommendation = result?.recommendation;
  const agentDecision = result?.agent_decision;

  return (
    <div className="app">
      {/* Header */}
      <header className="header">
        <div>
          <div className="brand">
            <span className="brand-icon">❄</span>
            <span>CoolRoute</span>
          </div>

          <p className="tagline">
            AI-powered thermal-aware pedestrian navigation
          </p>
        </div>

        <div className="status">
          <span className="status-dot"></span>
          Thermal Intelligence Online
        </div>
      </header>

      {/* Main */}
      <main className="main">
        {/* Controls */}
        <section className="control-card">
          <div className="section-heading">
            <div>
              <h1>Find a Cooler Route</h1>
              <p>
                Compare routes using real-world thermal conditions.
              </p>
            </div>
          </div>

          <div className="input-grid">
            <label>
              <span>FROM</span>
              <input
                value={start}
                onChange={(event) =>
                  setStart(event.target.value)
                }
                placeholder="longitude, latitude"
              />
            </label>

            <label>
              <span>TO</span>
              <input
                value={end}
                onChange={(event) =>
                  setEnd(event.target.value)
                }
                placeholder="longitude, latitude"
              />
            </label>
          </div>

          <div className="options-grid">
            <label>
              <span>VEHICLE</span>
              <select
                value={vehicle}
                onChange={(event) =>
                  setVehicle(event.target.value)
                }
              >
                <option value="walking">🚶 Walking</option>
                <option value="bicycle">🚲 Bicycle</option>
                <option value="motorcycle">🏍 Motorcycle</option>
                <option value="car">🚗 Car</option>
                <option value="truck">🚚 Truck</option>
              </select>
            </label>

            <label>
              <span>PRIORITY</span>
              <select
                value={priority}
                onChange={(event) =>
                  setPriority(event.target.value)
                }
              >
                <option value="coolest">❄ Coolest</option>
                <option value="balanced">⚖ Balanced</option>
                <option value="fastest">⚡ Fastest</option>
              </select>
            </label>

            <label>
              <span>MAX EXTRA TIME</span>
              <select
                value={maxExtraMinutes}
                onChange={(event) =>
                  setMaxExtraMinutes(event.target.value)
                }
              >
                <option value="0">0 minutes</option>
                <option value="0.5">0.5 minutes</option>
                <option value="1">1 minute</option>
                <option value="2">2 minutes</option>
                <option value="5">5 minutes</option>
              </select>
            </label>
          </div>

          <button
            className="find-button"
            onClick={findCoolRoute}
            disabled={loading}
          >
            {loading
              ? "ANALYZING THERMAL CONDITIONS..."
              : "❄ FIND COOL ROUTE"}
          </button>

          {error && (
            <div className="error-box">
              <strong>Route analysis failed</strong>
              <p>{error}</p>
            </div>
          )}
        </section>

        {/* Results */}
        {result && recommended && (
          <>
            <section className="result-layout">
              {/* Recommended route */}
              <div className="recommended-card">
                <div className="recommended-label">
                  <span>✦</span>
                  AI RECOMMENDED ROUTE
                </div>

                <h2>{recommended.route_id}</h2>

                <div className="metrics">
                  <div>
                    <strong>
                      {(recommended.distance_m / 1000).toFixed(2)}
                    </strong>
                    <span>km</span>
                  </div>

                  <div>
                    <strong>
                      {recommended.duration_min.toFixed(2)}
                    </strong>
                    <span>min</span>
                  </div>

                  <div>
                    <strong>
                      {recommended.weighted_temperature.toFixed(2)}
                    </strong>
                    <span>°C</span>
                  </div>
                </div>

                <div className="thermal-badge">
                  🌡 {recommended.thermal_level}
                </div>

                <div className="thermal-score">
                  Thermal score:{" "}
                  <strong>
                    {recommended.thermal_score.toFixed(2)}
                  </strong>
                  /100
                </div>
              </div>

              {/* AI explanation */}
              <div className="ai-card">
                <div className="ai-heading">
                  <span>🤖</span>
                  <div>
                    <h3>CoolRoute AI</h3>
                    <span>Decision explanation</span>
                  </div>
                </div>

                <p className="ai-message">
                  {agentDecision?.message ||
                    recommendation?.message ||
                    "Route selected based on thermal and travel conditions."}
                </p>

                {agentDecision && (
                  <div className="decision-details">
                    <div>
                      <span>Decision</span>
                      <strong>
                        {agentDecision.decision.replaceAll(
                          "_",
                          " "
                        )}
                      </strong>
                    </div>

                    <div>
                      <span>Confidence</span>
                      <strong>
                        {Math.round(
                          agentDecision.confidence * 100
                        )}
                        %
                      </strong>
                    </div>

                    <div>
                      <span>Tradeoff</span>
                      <strong>
                        {agentDecision.extra_time_minutes.toFixed(
                          2
                        )}{" "}
                        min
                      </strong>
                    </div>
                  </div>
                )}
              </div>
            </section>

            {/* Route comparison */}
            <section className="routes-card">
              <div className="card-title">
                <h2>Route Comparison</h2>
                <span>
                  {result.routes?.length || 0} eligible routes
                </span>
              </div>

              <div className="route-list">
                {result.routes?.map((route) => (
                  <div
                    className={`route-row ${
                      route.route_id === recommended.route_id
                        ? "selected"
                        : ""
                    }`}
                    key={route.route_id}
                  >
                    <div className="route-name">
                      {route.route_id ===
                        recommended.route_id && (
                        <span className="recommended-dot">
                          ✓
                        </span>
                      )}

                      <strong>{route.route_id}</strong>
                    </div>

                    <div>
                      {(
                        route.distance_m / 1000
                      ).toFixed(2)}{" "}
                      km
                    </div>

                    <div>
                      {route.duration_min.toFixed(2)} min
                    </div>

                    <div>
                      {route.thermal.weighted_temperature.toFixed(
                        2
                      )}
                      °C
                    </div>

                    <div>
                      {route.thermal.thermal_score.toFixed(
                        2
                      )}
                      /100
                    </div>

                    <div className="route-level">
                      {route.thermal.thermal_level}
                    </div>
                  </div>
                ))}
              </div>
            </section>

            {/* Thermal insight */}
            <section className="insight-card">
              <div className="insight-icon">🌡️</div>

              <div>
                <h3>Thermal Insight</h3>

                <p>
                  {recommendation?.reason ||
                    "CoolRoute selected the route with the best thermal tradeoff."}
                </p>

                {recommendation?.temperature_difference_c !==
                  undefined && (
                  <p className="secondary">
                    Temperature advantage:{" "}
                    <strong>
                      {recommendation.temperature_difference_c.toFixed(
                        2
                      )}
                      °C
                    </strong>
                    {" • "}
                    Additional travel:{" "}
                    <strong>
                      {recommendation.extra_time_minutes.toFixed(
                        2
                      )}{" "}
                      min
                    </strong>
                  </p>
                )}
              </div>
            </section>
          </>
        )}

        {/* Initial state */}
        {!result && !loading && (
          <section className="empty-state">
            <div className="empty-icon">❄</div>
            <h2>Ready to find a cooler path?</h2>
            <p>
              Enter your route preferences and let CoolRoute
              analyze thermal conditions.
            </p>
          </section>
        )}
      </main>

      <footer>
        <span>CoolRoute</span>
        <span>FortyGuard Thermal Data</span>
        <span>OpenRouteService Routing</span>
        <span>Agentic Route Intelligence</span>
      </footer>
    </div>
  );
}

export default App;