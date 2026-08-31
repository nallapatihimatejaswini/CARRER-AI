import { useState } from "react";
import "./App.css";

function App() {
  const [name, setName] = useState("");
  const [skills, setSkills] = useState("");
  const [interests, setInterests] = useState("");
  const [cgpa, setCgpa] = useState("");

  const [recommendations, setRecommendations] = useState([]);
  const [predictedCareer, setPredictedCareer] = useState("");
  const [mlConfidence, setMlConfidence] = useState(0);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const getRecommendations = async (e) => {
    e.preventDefault();

    setLoading(true);
    setError("");

    setRecommendations([]);
    setPredictedCareer("");
    setMlConfidence(0);

    try {
      const response = await fetch(
        "http://127.0.0.1:8000/api/recommend",
        {
          method: "POST",

          headers: {
            "Content-Type": "application/json",
          },

          body: JSON.stringify({
            name: name,

            skills: skills
              .split(",")
              .map((skill) => skill.trim().toLowerCase())
              .filter(Boolean),

            interests: interests
              .split(",")
              .map((interest) => interest.trim())
              .filter(Boolean),

            cgpa: Number(cgpa),
          }),
        }
      );

      if (!response.ok) {
        throw new Error(`Server returned ${response.status}`);
      }

      const data = await response.json();

      console.log("CareerAI API Response:", data);

      setPredictedCareer(data.predicted_career || "");

      setMlConfidence(
        Number(data.ml_confidence || 0)
      );

      setRecommendations(
        data.recommendations || []
      );

    } catch (err) {
      console.error("CareerAI Error:", err);

      setError(
        "Could not connect to CareerAI backend. Please make sure FastAPI is running on port 8000."
      );
    } finally {
      setLoading(false);
    }
  };


  const showCareerDetails = (career) => {
    const matched =
      career.matched_skills?.length > 0
        ? career.matched_skills.join(", ")
        : "None";

    const missing =
      career.missing_skills?.length > 0
        ? career.missing_skills.join(", ")
        : "None";

    const roadmap =
      career.roadmap?.length > 0
        ? career.roadmap
            .map((step, index) => `${index + 1}. ${step}`)
            .join("\n")
        : "Roadmap unavailable";

    alert(
      `${career.career}

Match: ${career.match_percentage}%

${career.description}

Matched Skills:
${matched}

Skills to Learn:
${missing}

Salary:
${career.salary}

Demand:
${career.demand}

Career Roadmap:
${roadmap}`
    );
  };


  return (
    <div className="app">

      {/* ================================================= */}
      {/* HERO */}
      {/* ================================================= */}

      <header className="hero">

        <div className="hero-content">

          <div className="logo">
            CareerAI
          </div>

          <h1>
            AI-Powered Career
            <span> Recommendation Platform</span>
          </h1>

          <p>
            Discover the best career paths based on your
            skills, interests and academic profile.
          </p>

        </div>

      </header>


      {/* ================================================= */}
      {/* MAIN */}
      {/* ================================================= */}

      <main className="container">


        {/* ================================================= */}
        {/* PROFILE FORM */}
        {/* ================================================= */}

        <section className="profile-card">

          <div className="section-title">

            <span className="icon">
              🎓
            </span>

            <div>

              <h2>
                Student Profile
              </h2>

              <p>
                Enter your information and let CareerAI
                find suitable career paths.
              </p>

            </div>

          </div>


          <form onSubmit={getRecommendations}>

            {/* NAME */}

            <div className="form-group">

              <label>
                Name
              </label>

              <input
                type="text"
                placeholder="Enter your name"
                value={name}
                onChange={(e) =>
                  setName(e.target.value)
                }
                required
              />

            </div>


            {/* SKILLS */}

            <div className="form-group">

              <label>
                Skills
              </label>

              <input
                type="text"
                placeholder="Python, Machine Learning, Pandas, NumPy"
                value={skills}
                onChange={(e) =>
                  setSkills(e.target.value)
                }
                required
              />

              <small>
                Separate skills using commas.
              </small>

            </div>


            {/* INTERESTS */}

            <div className="form-group">

              <label>
                Interests
              </label>

              <input
                type="text"
                placeholder="AI, Data Science, Web Development"
                value={interests}
                onChange={(e) =>
                  setInterests(e.target.value)
                }
                required
              />

              <small>
                Separate interests using commas.
              </small>

            </div>


            {/* CGPA */}

            <div className="form-group">

              <label>
                CGPA
              </label>

              <input
                type="number"
                min="0"
                max="10"
                step="0.1"
                placeholder="Enter CGPA"
                value={cgpa}
                onChange={(e) =>
                  setCgpa(e.target.value)
                }
                required
              />

            </div>


            {/* BUTTON */}

            <button
              type="submit"
              className="recommend-button"
              disabled={loading}
            >

              {loading
                ? "🔄 Analyzing Your Profile..."
                : "✨ Get Career Recommendations"}

            </button>

          </form>


          {/* ERROR */}

          {error && (

            <div className="error-box">

              ❌ {error}

            </div>

          )}

        </section>


        {/* ================================================= */}
        {/* ML PREDICTION */}
        {/* ================================================= */}

        {predictedCareer && (

          <section className="prediction-card">

            <div className="prediction-icon">
              🤖
            </div>

            <div>

              <p className="prediction-label">
                AI PREDICTION
              </p>

              <h2>
                {predictedCareer}
              </h2>

              <p>
                CareerAI's Random Forest model
                identified this as your strongest
                career match.
              </p>

            </div>

            <div className="confidence-box">

              <strong>
                {mlConfidence}%
              </strong>

              <span>
                ML Confidence
              </span>

            </div>

          </section>

        )}


        {/* ================================================= */}
        {/* RECOMMENDATIONS */}
        {/* ================================================= */}

        {recommendations.length > 0 && (

          <section className="recommendations">


            <div className="recommendation-heading">

              <span>
                🎯
              </span>

              <div>

                <h2>
                  Recommended Careers
                </h2>

                <p>
                  CareerAI ranked these careers
                  using your skills and the ML model.
                </p>

              </div>

            </div>


            <div className="career-grid">

              {recommendations.map(
                (career, index) => (

                  <div
                    className="career-card"
                    key={career.career}
                  >


                    {/* RANK */}

                    <div className="rank">

                      #{index + 1}

                    </div>


                    {/* CAREER */}

                    <h3>
                      {career.career}
                    </h3>


                    {/* MATCH */}

                    <div className="match">

                      Match:{" "}
                      {career.match_percentage}%

                    </div>


                    {/* DESCRIPTION */}

                    <p className="description">

                      {career.description}

                    </p>


                    {/* REQUIRED SKILLS */}

                    <h4>
                      Skills Analysis
                    </h4>


                    <div className="skills">


                      {career.matched_skills?.map(
                        (skill, i) => (

                          <span
                            className="skill matched"
                            key={`matched-${i}`}
                          >
                            ✓ {skill}
                          </span>

                        )
                      )}


                      {career.missing_skills?.map(
                        (skill, i) => (

                          <span
                            className="skill missing"
                            key={`missing-${i}`}
                          >
                            + Learn: {skill}
                          </span>

                        )
                      )}

                    </div>


                    {/* SALARY / DEMAND */}

                    <div className="career-info">

                      <div>

                        <strong>
                          💰 Salary
                        </strong>

                        <span>
                          {career.salary}
                        </span>

                      </div>


                      <div>

                        <strong>
                          📈 Demand
                        </strong>

                        <span>
                          {career.demand}
                        </span>

                      </div>

                    </div>


                    {/* DETAILS BUTTON */}

                    <button
                      className="details-button"
                      onClick={() =>
                        showCareerDetails(career)
                      }
                    >
                      View Career Details →
                    </button>


                    {/* ROADMAP */}

                    {career.roadmap?.length > 0 && (

                      <div className="roadmap-preview">

                        <h4>
                          🛣️ Career Roadmap
                        </h4>

                        {career.roadmap
                          .slice(0, 3)
                          .map(
                            (step, i) => (

                              <div
                                className="roadmap-step"
                                key={i}
                              >

                                <span>
                                  {i + 1}
                                </span>

                                <p>
                                  {step}
                                </p>

                              </div>

                            )
                          )}

                        {career.roadmap.length > 3 && (

                          <p className="more-steps">

                            +{" "}
                            {career.roadmap.length - 3}
                            {" "}more steps

                          </p>

                        )}

                      </div>

                    )}


                    {/* LEARNING LINKS */}

                    {career.links &&
                      Object.keys(career.links).length > 0 && (

                        <div className="learning-links">

                          <h4>
                            📚 Learning Resources
                          </h4>

                          <div>

                            {Object.entries(
                              career.links
                            ).map(
                              ([title, url]) => (

                                <a
                                  key={title}
                                  href={url}
                                  target="_blank"
                                  rel="noopener noreferrer"
                                >
                                  {title} ↗
                                </a>

                              )
                            )}

                          </div>

                        </div>

                      )}

                  </div>

                )
              )}

            </div>

          </section>

        )}

      </main>


      {/* ================================================= */}
      {/* FOOTER */}
      {/* ================================================= */}

      <footer>

        CareerAI • Intelligent Student Career Platform

      </footer>

    </div>
  );
}

export default App;