import { useState } from "react";

function App() {
  const [selectedFile, setSelectedFile] = useState(null);

  const handleFileChange = (event) => {
    setSelectedFile(event.target.files[0]);
  };

  const handleUpload = () => {
    if (selectedFile) {
      pywebview.api.log(`Uploading file: ${selectedFile.name}`);
    }
  }

  return (
    <>
      <h1>PROTOTYPE v0.0.1</h1>
      <input type="file" id="fileInput" accept="pdf" onChange={handleFileChange} />
      {selectedFile && (
        <p>
            Selected file: <span id="fileNameDisplay">{selectedFile.name}</span>
        </p>
      )}
      
      <button className="p-4 bg-blue-500 text-white rounded hover:bg-blue-600" onClick={handleUpload}>
        Upload
      </button>
    </>
  );
}

export default App;
