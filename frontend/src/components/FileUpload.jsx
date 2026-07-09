import { useState } from "react";
import api from "../services/api";

export default function FileUpload() {

  const [file, setFile] = useState(null);
  const [result, setResult] = useState("");
  const [loading, setLoading] = useState(false);

  const uploadFile = async () => {

    if (!file) return;

    const formData = new FormData();

    formData.append("file", file);
    formData.append(
      "query",
      "Analyze this lab report"
    );

    try {

      setLoading(true);

      const res = await api.post(
        "/analyze/lab",
        formData,
        {
          headers: {
            "Content-Type":
              "multipart/form-data"
          }
        }
      );

      setResult(res.data.answer);

    } catch (error) {

      console.error(error);
      setResult("Upload Failed");

    } finally {

      setLoading(false);

    }
  };

  return (
    <div className="upload-card">

      <h3>Lab Report Analysis</h3>

      <input
        type="file"
        accept=".pdf"
        onChange={(e) =>
          setFile(e.target.files[0])
        }
      />

      <button onClick={uploadFile}>
        Analyze Report
      </button>

      {loading && (
        <p>Analyzing...</p>
      )}

      {result && (
        <div className="upload-result">
          {result}
        </div>
      )}

    </div>
  );
}