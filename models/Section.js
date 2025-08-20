const mongoose = require('mongoose');

const SectionSchema = new mongoose.Schema({
    title: String,
    content: String,
    type: { type: String, enum: ['profile', 'skills', 'experience', 'project', 'education', 'award', 'course', 'custom'] },
    order: Number,
    image: String,
    resume: String
});

module.exports = mongoose.model('Section', SectionSchema);
