const express = require('express');
const router = express.Router();
const { handleUpload } = require('../controllers/reportController');
const upload = require('../middlewares/uploadMiddleware');

// POST /api/report - accepts file upload
router.post('/report', upload.single('file'), handleUpload);

module.exports = router;
