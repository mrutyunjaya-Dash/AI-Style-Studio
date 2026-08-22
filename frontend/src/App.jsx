import { useRef, useState } from "react";
import "./App.css";
import LandingPage from "./LandingPage";

const API_URL = "http://127.0.0.1:8000";


function App() {
  const contentInputRef = useRef(null);
  const styleInputRef = useRef(null);

  const [showStudio, setShowStudio] = useState(false);

  const [contentImage, setContentImage] = useState(null);
  const [styleImage, setStyleImage] = useState(null);

  const [engine, setEngine] = useState("ai");

  const [resultImage, setResultImage] = useState(null);

  const [isGenerating, setIsGenerating] = useState(false);

  const [error, setError] = useState(null);


  // ==========================================================
  // CONTENT IMAGE
  // ==========================================================

  const handleContentUpload = (event) => {
    const file = event.target.files?.[0];

    if (!file) {
      return;
    }

    setContentImage({
      file,
      preview: URL.createObjectURL(file),
    });

    setResultImage(null);
    setError(null);
  };


  // ==========================================================
  // STYLE IMAGE
  // ==========================================================

  const handleStyleUpload = (event) => {
    const file = event.target.files?.[0];

    if (!file) {
      return;
    }

    setStyleImage({
      file,
      preview: URL.createObjectURL(file),
    });

    setResultImage(null);
    setError(null);
  };


  // ==========================================================
  // GENERATE
  // ==========================================================

  const handleGenerate = async () => {

    setError(null);
    setResultImage(null);


    // --------------------------------------------------------
    // Validate images
    // --------------------------------------------------------

    if (!contentImage) {
      setError(
        "Please upload a content image first."
      );

      return;
    }


    if (!styleImage) {
      setError(
        "Please upload a style reference first."
      );

      return;
    }


    setIsGenerating(true);


    try {

      const formData = new FormData();


      // ------------------------------------------------------
      // Select endpoint
      // ------------------------------------------------------

      let endpoint;


      if (engine === "ai") {

        endpoint =
          `${API_URL}/api/style/generate`;

        formData.append(
          "content_image",
          contentImage.file
        );

        formData.append(
          "reference_image",
          styleImage.file
        );

        formData.append(
          "style_strength",
          "0.45"
        );

        formData.append(
          "strength",
          "0.40"
        );

        formData.append(
          "guidance_scale",
          "7"
        );

        formData.append(
          "steps",
          "30"
        );

        formData.append(
          "seed",
          "42"
        );

      } else {

        endpoint =
          `${API_URL}/api/nst/generate`;

        formData.append(
          "content_image",
          contentImage.file
        );

        formData.append(
          "style_image",
          styleImage.file
        );

      }


      // ------------------------------------------------------
      // Send request
      // ------------------------------------------------------

      const response = await fetch(
        endpoint,
        {
          method: "POST",
          body: formData,
        }
      );


      // ------------------------------------------------------
      // Handle backend error
      // ------------------------------------------------------

      if (!response.ok) {

        let message =
          "Image generation failed.";

        try {

          const data =
            await response.json();

          if (data.detail) {
            message = data.detail;
          }

        } catch {
          // Backend didn't return JSON.
        }

        throw new Error(message);
      }


      // ------------------------------------------------------
      // Receive generated PNG
      // ------------------------------------------------------

      const blob =
        await response.blob();


      const imageUrl =
        URL.createObjectURL(blob);


      setResultImage(imageUrl);

    } catch (err) {

      console.error(err);

      setError(
        err.message ||
        "Something went wrong while generating the image."
      );

    } finally {

      setIsGenerating(false);

    }
  };


    if (!showStudio) {
    return (
      <LandingPage
        onStart={() => setShowStudio(true)}
      />
    );
  }


  return (
    <div className="app">

      {/* =====================================================
          HEADER
          ===================================================== */}

      <header className="header">

        <div className="brand">

          <div className="brand-mark">
            AI
          </div>

          <div>
            <h1>Style Studio</h1>

            <p>
              Transform images with AI
            </p>
          </div>

        </div>


        <div className="status">

          <span className="status-dot"></span>

          AI Engine Ready

        </div>

      </header>


      {/* =====================================================
          MAIN
          ===================================================== */}

      <main className="main">


        {/* ===================================================
            HERO
            =================================================== */}

        <section className="hero">

          <span className="eyebrow">
            AI IMAGE TRANSFORMATION
          </span>

          <h2>
            Turn your images into
            <span> art.</span>
          </h2>

          <p>
            Upload an image, choose a style,
            and let AI transform it.
          </p>

        </section>


        {/* ===================================================
            WORKSPACE
            =================================================== */}

        <section className="workspace">

          <div className="workspace-card">


            <div className="workspace-header">

              <div>

                <h3>
                  Style Workspace
                </h3>

                <p>
                  Choose your images and
                  transformation engine.
                </p>

              </div>

            </div>


            {/* =================================================
                UPLOAD AREA
                ================================================= */}

            <div className="upload-grid">


              {/* CONTENT */}

              <div
                className={`upload-card ${
                  contentImage
                    ? "has-image"
                    : ""
                }`}
              >

                {contentImage ? (

                  <img
                    src={contentImage.preview}
                    alt="Content preview"
                    className="image-preview"
                  />

                ) : (

                  <>

                    <div className="upload-icon">
                      +
                    </div>

                    <h4>
                      Content Image
                    </h4>

                    <p>
                      Upload the image you
                      want to transform.
                    </p>

                  </>

                )}


                <input
                  ref={contentInputRef}
                  type="file"
                  accept="image/png,image/jpeg,image/webp"
                  onChange={handleContentUpload}
                  hidden
                />


                <button
                  type="button"
                  onClick={() =>
                    contentInputRef.current?.click()
                  }
                >
                  {contentImage
                    ? "Change Image"
                    : "Upload Image"}
                </button>

              </div>


              {/* STYLE */}

              <div
                className={`upload-card ${
                  styleImage
                    ? "has-image"
                    : ""
                }`}
              >

                {styleImage ? (

                  <img
                    src={styleImage.preview}
                    alt="Style preview"
                    className="image-preview"
                  />

                ) : (

                  <>

                    <div className="upload-icon">
                      +
                    </div>

                    <h4>
                      Style Reference
                    </h4>

                    <p>
                      Upload an image containing
                      the style you want.
                    </p>

                  </>

                )}


                <input
                  ref={styleInputRef}
                  type="file"
                  accept="image/png,image/jpeg,image/webp"
                  onChange={handleStyleUpload}
                  hidden
                />


                <button
                  type="button"
                  onClick={() =>
                    styleInputRef.current?.click()
                  }
                >
                  {styleImage
                    ? "Change Style"
                    : "Upload Style"}
                </button>

              </div>

            </div>


            {/* =================================================
                ENGINE
                ================================================= */}

            <div className="engine-section">

              <h4>
                Transformation Engine
              </h4>


              <div className="engine-options">


                {/* AI */}

                <button
                  type="button"
                  className={`engine-option ${
                    engine === "ai"
                      ? "active"
                      : ""
                  }`}
                  onClick={() =>
                    setEngine("ai")
                  }
                >

                  <div>

                    <strong>
                      AI Style
                    </strong>

                    <span>
                      SD 1.5 + IP-Adapter
                    </span>

                  </div>


                  {engine === "ai" && (

                    <span className="check">
                      ✓
                    </span>

                  )}

                </button>


                {/* NST */}

                <button
                  type="button"
                  className={`engine-option ${
                    engine === "nst"
                      ? "active"
                      : ""
                  }`}
                  onClick={() =>
                    setEngine("nst")
                  }
                >

                  <div>

                    <strong>
                      Classic NST
                    </strong>

                    <span>
                      VGG19 Neural Style Transfer
                    </span>

                  </div>


                  {engine === "nst" && (

                    <span className="check">
                      ✓
                    </span>

                  )}

                </button>


              </div>

            </div>


            {/* =================================================
                ENGINE INFO
                ================================================= */}

            <div className="engine-info">

              {engine === "ai" ? (

                <>

                  <strong>
                    AI Style Transfer
                  </strong>

                  <p>
                    Uses Stable Diffusion and
                    IP-Adapter to reinterpret your
                    content image using the
                    reference image.
                  </p>

                </>

              ) : (

                <>

                  <strong>
                    Classic Neural Style Transfer
                  </strong>

                  <p>
                    Uses VGG19 feature extraction
                    and Gram matrices to transfer
                    the visual style onto your image.
                  </p>

                </>

              )}

            </div>


            {/* =================================================
                ERROR
                ================================================= */}

            {error && (

              <div className="error-message">
                {error}
              </div>

            )}


            {/* =================================================
                GENERATE
                ================================================= */}

            <button
              type="button"
              className="generate-button"
              onClick={handleGenerate}
              disabled={isGenerating}
            >

              {isGenerating
                ? "Generating..."
                : "Generate Styled Image"}

            </button>


            {/* =================================================
                RESULT
                ================================================= */}

            {resultImage && (

              <div className="result-section">

                <div className="result-header">

                  <div>

                    <span className="eyebrow">
                      RESULT
                    </span>

                    <h3>
                      Your styled image
                    </h3>

                  </div>

                </div>


                <div className="result-image-container">

                  <img
                    src={resultImage}
                    alt="Generated result"
                    className="result-image"
                  />

                </div>


                <a
                  href={resultImage}
                  download="ai-style-studio-result.png"
                  className="download-button"
                >
                  Download Image
                </a>

              </div>

            )}

          </div>

        </section>

      </main>

    </div>
  );
}


export default App;