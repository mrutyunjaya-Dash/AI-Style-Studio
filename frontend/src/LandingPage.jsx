import "./LandingPage.css";


function LandingPage({ onStart }) {
  return (
    <div className="landing-page">

      {/* =====================================================
          NAVBAR
          ===================================================== */}

      <nav className="landing-nav">

        <div className="landing-logo">

          <div className="landing-logo-mark">
            AI
          </div>

          <span>
            Style Studio
          </span>

        </div>


        <div className="landing-nav-links">

          <a href="#features">
            Features
          </a>

          <a href="#how-it-works">
            How it works
          </a>

          <button
            type="button"
            onClick={onStart}
          >
            Open Studio
          </button>

        </div>

      </nav>


      {/* =====================================================
          HERO
          ===================================================== */}

      <main>

        <section className="landing-hero">

          {/* Animated background */}

          <div className="hero-glow hero-glow-one"></div>
          <div className="hero-glow hero-glow-two"></div>


          {/* Floating visual */}

          <div className="floating-card floating-card-left">

            <div className="mini-art mini-art-sketch">
              <span></span>
              <span></span>
              <span></span>
            </div>

            <div className="floating-label">
              Classic NST
            </div>

          </div>


          <div className="floating-card floating-card-right">

            <div className="mini-art mini-art-ai">
              <div className="ai-face">
                <div></div>
                <div></div>
              </div>
            </div>

            <div className="floating-label">
              AI Style
            </div>

          </div>


          <div className="hero-content">

            <div className="hero-badge">
              <span className="badge-dot"></span>

              AI POWERED IMAGE TRANSFORMATION

            </div>


            <h1>

              Turn your images

              <br />

              <span>into art.</span>

            </h1>


            <p className="hero-description">

              Transform ordinary photos into
              stunning artwork using neural style
              transfer and generative AI.

            </p>


            <div className="hero-actions">

              <button
                type="button"
                className="primary-cta"
                onClick={onStart}
              >

                Start Creating

                <span className="cta-arrow">
                  →
                </span>

              </button>


              <a
                href="#how-it-works"
                className="secondary-cta"
              >
                See how it works
              </a>

            </div>


            <div className="hero-meta">

              <span>
                ✓ VGG19 Neural Style Transfer
              </span>

              <span>
                ✓ Stable Diffusion + IP-Adapter
              </span>

              <span>
                ✓ Runs locally
              </span>

            </div>

          </div>


          {/* =================================================
              HERO IMAGE STAGE
              ================================================= */}

          <div className="hero-stage">

            <div className="stage-orbit orbit-one"></div>
            <div className="stage-orbit orbit-two"></div>


            <div className="stage-card">

              <div className="stage-topbar">

                <div className="stage-dots">
                  <span></span>
                  <span></span>
                  <span></span>
                </div>

                <span>
                  STYLE STUDIO
                </span>

              </div>


              <div className="stage-content">

                <div className="stage-image original-image">

                  <div className="portrait">

                    <div className="portrait-hair"></div>

                    <div className="portrait-face">

                      <div className="eye eye-left"></div>
                      <div className="eye eye-right"></div>

                      <div className="nose"></div>

                      <div className="mouth"></div>

                    </div>

                  </div>

                </div>


                <div className="stage-arrow">
                  →
                </div>


                <div className="stage-image generated-image">

                  <div className="generated-lines">

                    <span></span>
                    <span></span>
                    <span></span>
                    <span></span>
                    <span></span>

                  </div>

                  <div className="generated-portrait">

                    <div></div>
                    <div></div>
                    <div></div>

                  </div>

                </div>

              </div>


              <div className="stage-footer">

                <span>
                  Content
                </span>

                <span>
                  AI Style
                </span>

                <span className="stage-status">
                  ● Generated
                </span>

              </div>

            </div>

          </div>

        </section>


        {/* ===================================================
            FEATURES
            =================================================== */}

        <section
          className="landing-section"
          id="features"
        >

          <div className="section-heading">

            <span>
              POWERFUL ENGINES
            </span>

            <h2>
              Two ways to create.
            </h2>

            <p>
              Choose the approach that fits
              your creative vision.
            </p>

          </div>


          <div className="feature-grid">


            <article className="feature-card">

              <div className="feature-number">
                01
              </div>

              <div className="feature-icon">
                ◇
              </div>

              <h3>
                Classic NST
              </h3>

              <p>
                Transfer the visual characteristics
                of one image onto another using
                VGG19 feature extraction and
                Gram matrices.
              </p>

              <div className="feature-tech">
                VGG19 · PyTorch · CUDA
              </div>

            </article>


            <article className="feature-card feature-card-highlight">

              <div className="feature-number">
                02
              </div>

              <div className="feature-icon">
                ✦
              </div>

              <h3>
                AI Style
              </h3>

              <p>
                Combine Stable Diffusion with
                IP-Adapter to create powerful
                reference-guided transformations.
              </p>

              <div className="feature-tech">
                SD 1.5 · IP-Adapter · CUDA
              </div>

            </article>

          </div>

        </section>


        {/* ===================================================
            HOW IT WORKS
            =================================================== */}

        <section
          className="landing-section process-section"
          id="how-it-works"
        >

          <div className="section-heading">

            <span>
              SIMPLE WORKFLOW
            </span>

            <h2>
              From photo to artwork.
            </h2>

          </div>


          <div className="process-grid">

            <div className="process-step">

              <div className="process-number">
                01
              </div>

              <h3>
                Upload
              </h3>

              <p>
                Choose the image you want
                to transform and a style
                reference.
              </p>

            </div>


            <div className="process-line"></div>


            <div className="process-step">

              <div className="process-number">
                02
              </div>

              <h3>
                Choose
              </h3>

              <p>
                Select Classic NST or the
                modern AI Style engine.
              </p>

            </div>


            <div className="process-line"></div>


            <div className="process-step">

              <div className="process-number">
                03
              </div>

              <h3>
                Generate
              </h3>

              <p>
                Let the AI engine transform
                your image into artwork.
              </p>

            </div>

          </div>

        </section>


        {/* ===================================================
            FINAL CTA
            =================================================== */}

        <section className="final-cta">

          <div className="final-glow"></div>

          <span>
            YOUR NEXT CREATION STARTS HERE
          </span>

          <h2>
            Ready to make something
            <br />
            <em>beautiful?</em>
          </h2>

          <button
            type="button"
            onClick={onStart}
          >
            Open Style Studio
            <span>→</span>
          </button>

        </section>

      </main>


      {/* =====================================================
          FOOTER
          ===================================================== */}

      <footer className="landing-footer">

        <div className="landing-logo">

          <div className="landing-logo-mark">
            AI
          </div>

          <span>
            Style Studio
          </span>

        </div>

        <p>
          AI-powered image transformation.
        </p>

      </footer>

    </div>
  );
}


export default LandingPage;