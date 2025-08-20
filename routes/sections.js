const express = require('express');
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
