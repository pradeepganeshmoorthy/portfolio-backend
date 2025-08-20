# Create backend folder structure and files
import os
from zipfile import ZipFile

backend_dir = 'portfolio_backend'
os.makedirs(os.path.join(backend_dir, 'models'), exist_ok=True)
os.makedirs(os.path.join(backend_dir, 'routes'), exist_ok=True)

files_content = {
    os.path.join(backend_dir, 'package.json'): '''{
  "name": "portfolio-backend",
  "version": "1.0.0",
  "main": "app.js",
  "scripts": { "start": "node app.js" },
  "dependencies": {
    "bcryptjs": "^2.4.3",
    "body-parser": "^1.19.0",
    "cors": "^2.8.5",
    "dotenv": "^16.0.3",
    "express": "^4.17.1",
    "jsonwebtoken": "^9.0.1",
    "mongoose": "^6.6.5",
    "multer": "^1.4.5"
  }
}
''',

    os.path.join(backend_dir, '.env'): '''MONGO_URI=mongodb+srv://<user>:<pass>@<cluster>.mongodb.net/portfolio
JWT_SECRET=SuperSecretToken1234
''',

    os.path.join(backend_dir, 'app.js'): '''require('dotenv').config();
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
''',

    os.path.join(backend_dir, 'models', 'Section.js'): '''const mongoose = require('mongoose');

const SectionSchema = new mongoose.Schema({
    title: String,
    content: String,
    type: { type: String, enum: ['profile', 'skills', 'experience', 'project', 'education', 'award', 'course', 'custom'] },
    order: Number,
    image: String,
    resume: String
});

module.exports = mongoose.model('Section', SectionSchema);
''',

    os.path.join(backend_dir, 'models', 'User.js'): '''const mongoose = require('mongoose');
const bcrypt = require('bcryptjs');

const UserSchema = new mongoose.Schema({
    email: String,
    password: String
});

UserSchema.methods.comparePassword = function(candidatePassword) {
    return bcrypt.compare(candidatePassword, this.password);
};

module.exports = mongoose.model('User', UserSchema);
''',

    os.path.join(backend_dir, 'routes', 'auth.js'): '''const express = require('express');
const jwt = require('jsonwebtoken');
const bcrypt = require('bcryptjs');
const router = express.Router();
const User = require('../models/User');

router.post('/login', async (req, res) => {
    const { email, password } = req.body;
    const user = await User.findOne({ email });
    if (!user) return res.status(401).json({ message: 'Auth failed' });
    const match = await user.comparePassword(password);
    if (!match) return res.status(401).json({ message: 'Auth failed' });
    const token = jwt.sign({ email:user.email }, process.env.JWT_SECRET, { expiresIn: '1h' });
    res.json({ token });
});
module.exports = router;
''',

    os.path.join(backend_dir, 'routes', 'sections.js'): '''const express = require('express');
const router = express.Router();
const Section = require('../models/Section');
const jwt = require('jsonwebtoken');
const multer = require('multer');
const path = require('path');

const storage = multer.diskStorage({
    destination: './uploads',
    filename: function (req, file, cb) {
        cb(null, Date.now() + path.extname(file.originalname));
    }
});
const upload = multer({ storage: storage });

function authMiddleware(req, res, next) {
    const token = req.headers['authorization'];
    if (!token) return res.status(403).json({ message: 'No token' });
    try {
        jwt.verify(token.split(' ')[1], process.env.JWT_SECRET);
        next();
    } catch (err) {
        res.status(403).json({ message: 'Invalid token' });
    }
}

router.get('/', async (req, res) => {
    const sections = await Section.find().sort('order');
    res.json(sections);
});
router.post('/', authMiddleware, upload.single('file'), async (req, res) => {
    const { title, content, type, order } = req.body;
    let image = req.file ? `/uploads/${req.file.filename}` : undefined;
    const section = new Section({ title, content, type, order, image });
    await section.save();
    res.json(section);
});
router.put('/:id', authMiddleware, upload.single('file'), async (req, res) => {
    let opts = req.body;
    if (req.file) opts.image = `/uploads/${req.file.filename}`;
    const section = await Section.findByIdAndUpdate(req.params.id, opts, { new: true });
    res.json(section);
});
router.delete('/:id', authMiddleware, async (req, res) => {
    await Section.findByIdAndDelete(req.params.id);
    res.json({ message: 'Deleted' });
});
router.put('/reorder', authMiddleware, async (req, res) => {
    const orders = req.body.orders;
    for (let { id, order } of orders) await Section.findByIdAndUpdate(id, { order });
    res.json({ message: 'Order updated' });
});
module.exports = router;
'''
}

# Write files
for path, content in files_content.items():
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)

# Zip all files
zip_path = 'portfolio_backend.zip'
with ZipFile(zip_path, 'w') as zipf:
    for path in files_content:
        zipf.write(path, os.path.relpath(path, backend_dir))

zip_path