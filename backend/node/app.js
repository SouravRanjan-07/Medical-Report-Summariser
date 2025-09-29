// Node.js Express server that accepts uploads and forwards to Python service
const express = require('express');
const cors = require('cors');
const reportRoutes = require('./routes/reportRoutes');

const app = express();
app.use(cors());
app.use(express.json());

app.use('/api', reportRoutes);

const PORT = process.env.PORT || 3000;
app.listen(PORT, () => {
  console.log(`Node backend listening on port ${PORT}`);
  console.log('POST files to http://localhost:' + PORT + '/api/report');
});
