function uploadImage() {
    const fileInput = document.getElementById("fileInput");
    if (!fileInput.files.length) {
      alert("Please select an image first!");
      return;
    }
  
    const formData = new FormData();
    formData.append("file", fileInput.files[0]);
  
    const xhr = new XMLHttpRequest();
    xhr.open("POST", "/predict/", true);
    xhr.setRequestHeader("Accept", "application/json");
  
    xhr.onreadystatechange = function () {
      if (xhr.readyState === 4) {
        const resultEl = document.getElementById("result");
        if (xhr.status === 200) {
          const res = JSON.parse(xhr.responseText);
          if (res.error) {
            resultEl.innerText = "Error: " + res.error;
          } else {
            resultEl.innerText =
              `Predicted Class: ${res.class} (confidence: ${res.confidence})`;
          }
        } else {
          resultEl.innerText = "Error: Unable to classify.";
        }
      }
    };
  
    xhr.send(formData);
  }
  