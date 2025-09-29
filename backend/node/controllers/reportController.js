const axios = require('axios');
const fs = require('fs');
const FormData = require('form-data');

// Controller: receives the uploaded file from frontend,
// forwards it to the Python service, and returns the Python response.
exports.handleUpload = async (req, res) => {
  try {
    if (!req.file) {
      return res.status(400).json({ error: 'No file uploaded' });
    }

    // Prepare multipart/form-data to send to Python service
    const form = new FormData();
    form.append('file', fs.createReadStream(req.file.path), {
      filename: req.file.originalname,
    });

    // Python service assumed to be at http://localhost:8001/process
    const response = await axios.post('http://localhost:8001/process', form, {
      headers: {
        ...form.getHeaders(),
      },
      maxContentLength: Infinity,
      maxBodyLength: Infinity,
      timeout: 120000,
    });

    // Forward the Python response to the client
    return res.json(response.data);
  } catch (err) {
    console.error('Error forwarding to Python service:', err.message || err);
    // try to return inner response if present
    if (err.response && err.response.data) {
      return res.status(500).json({ error: 'Python service error', details: err.response.data });
    }
    return res.status(500).json({ error: 'Server error', message: err.message });
  } finally {
    // Clean up uploaded file
    if (req.file && req.file.path) {
      try {
        fs.unlinkSync(req.file.path);
      } catch (cleanupErr) {
        console.error('Error cleaning up file:', cleanupErr.message);
      }
    }
  }
};
