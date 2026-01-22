import React, { useState } from 'react';



function App() {
  const [selectedFile, setSelectedFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [errorMsg, setErrorMsg] = useState('');
  const [processedVideoUrl, setProcessedVideoUrl] = useState(null);

  const handleFileChange = (e) => {
    setSelectedFile(e.target.files[0]);
    setProcessedVideoUrl(null);
    setErrorMsg('');
  };

  const handleUpload = async () => {
    if (!selectedFile) {
      setErrorMsg('Please select a video file first.');
      return;
    }

    setUploading(true);
    setErrorMsg('');
    setProcessedVideoUrl(null);

    const formData = new FormData();
    formData.append('video', selectedFile);

    try {
      const response = await fetch('http://localhost:5000/upload_video', {
        method: 'POST',
        body: formData,
      });

      if (!response.ok) {
        // Try to parse JSON error
        let errorText = 'Upload failed';
        try {
          const errorData = await response.json();
          errorText = errorData.error || errorText;
        } catch {}

        throw new Error(errorText);
      }

      const blob = await response.blob();
      const url = URL.createObjectURL(blob);
      setProcessedVideoUrl(url);
    } catch (error) {
      setErrorMsg(error.message);
    } finally {
      setUploading(false);
    }
  };

  return (
    <div style={{ padding: 20, textAlign: 'center', color: '#333' }}>
      <h2>Helmet & Triple Riding Detection</h2>

      <input
        type="file"
        accept="video/*"
        onChange={handleFileChange}
        disabled={uploading}
      />

      <br /><br />

      <button onClick={handleUpload} disabled={uploading}>
        {uploading ? 'Uploading & Processing...' : 'Upload & Process Video'}
      </button>

      <br /><br />

      {errorMsg && <div style={{ color: 'red' }}>{errorMsg}</div>}

      {processedVideoUrl && (
        <div>
          <h3>Processed Video:</h3>
          <video
            src={processedVideoUrl}
            controls
            width="640"
            style={{ border: '1px solid #ccc' }}
          />
          <br />
          <a href={processedVideoUrl} download="processed_video.mp4">
            Download Processed Video
          </a>
        </div>
      )}
    </div>
  );
}

export default App;
