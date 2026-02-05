import { useState } from "react";

function App() {
  const [selectedFile, setSelectedFile] = useState(null);

  const handleFileChange = (event) => {
    pywebview.api.log(event.target.files);
    setSelectedFile(event.target.files[0]);
  };

  const handleUpload = () => {
    if (!selectedFile) return;
    // pywebview.api.convert_file(selectedFile);

    const reader = new FileReader();
    reader.readAsDataURL(selectedFile);
    reader.onload = async () => {
      const base64String = reader.result;
      const success = await pywebview.api.convert_file(base64String, selectedFile.name);
      if (success) {
        pywebview.api.log(success)
        alert("File uploaded successfully");
      } else {
        alert("ERROR: File conversion failed; Server did not return converted file.")
      }
    };
  };

  return (
    <>
      <h1>PROTOTYPE v0.0.1</h1>
      <input
        type="file"
        id="fileInput"
        accept="pdf"
        onChange={handleFileChange}
      />
      {selectedFile && (
        <p>
          Selected file: <span id="fileNameDisplay">{selectedFile.name}</span>
        </p>
      )}

      <button
        className="p-4 bg-blue-500 text-white rounded hover:bg-blue-600"
        onClick={handleUpload}
      >
        Upload
      </button>
    </>
  );
}

export default App;
