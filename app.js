require('dotenv').config();
const express = require('express');
const mongoose = require('mongoose');
const bodyParser = require('body-parser');
const cors = require('cors');
const sectionsRouter = require('./routes/sections');
const authRouter = require('./routes/auth');

const app = express();

app.use(cors());
app.use(bodyParser.json());
app.use('/uploads', express.static('uploads'));

mongoose.connect(process.env.MONGO_URI, { useNewUrlParser: true, useUnifiedTopology: true })
 .then(()=>console.log('MongoDB connected'))
 .catch(e=>console.log(e));

app.use('/api/sections', sectionsRouter);
app.use('/api/auth', authRouter);

app.listen(5000, ()=>console.log('Server started on port 5000'));
