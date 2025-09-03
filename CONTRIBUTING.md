# 🤝 Contributing to Jarvis 2.0

Thank you for your interest in contributing to Jarvis 2.0! This document provides guidelines and information for contributors.

## 🎯 Project Overview

Jarvis 2.0 is an advanced, offline AI assistant that runs entirely on your local machine. It integrates multiple AI technologies including:

- Local Large Language Models (LLMs)
- Stable Diffusion for image generation
- Voice recognition and synthesis
- Research and knowledge management
- Security testing tools

## 🚀 Getting Started

### Prerequisites
- Python 3.10+
- Node.js 18+
- Git
- Basic knowledge of Python, React, and AI/ML concepts

### Development Setup
1. **Fork the repository**
   ```bash
   git clone https://github.com/Geniusprabhat/jarvis-2.0.git
   cd jarvis-2.0
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   venv\Scripts\activate  # Windows
   source venv/bin/activate  # Linux/Mac
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   cd frontend
   npm install
   cd ..
   ```

4. **Set up pre-commit hooks**
   ```bash
   pip install pre-commit
   pre-commit install
   ```

## 📝 Development Guidelines

### Code Style

#### Python
- Follow [PEP 8](https://www.python.org/dev/peps/pep-0008/) style guidelines
- Use type hints for function parameters and return values
- Write docstrings for all functions and classes
- Maximum line length: 88 characters (Black formatter)

```python
def process_audio(audio_data: bytes, sample_rate: int = 16000) -> str:
    """
    Process audio data and return transcribed text.
    
    Args:
        audio_data: Raw audio data in bytes
        sample_rate: Audio sample rate in Hz
        
    Returns:
        Transcribed text from audio
        
    Raises:
        AudioProcessingError: If audio processing fails
    """
    # Implementation here
    pass
```

#### JavaScript/React
- Follow [Airbnb JavaScript Style Guide](https://github.com/airbnb/javascript)
- Use functional components with hooks
- Prefer TypeScript when possible
- Use meaningful variable and function names

```javascript
const AudioProcessor = ({ audioData, onProcessed }) => {
  const [isProcessing, setIsProcessing] = useState(false);
  
  const handleProcess = useCallback(async () => {
    setIsProcessing(true);
    try {
      const result = await processAudio(audioData);
      onProcessed(result);
    } catch (error) {
      console.error('Audio processing failed:', error);
    } finally {
      setIsProcessing(false);
    }
  }, [audioData, onProcessed]);
  
  return (
    <button onClick={handleProcess} disabled={isProcessing}>
      {isProcessing ? 'Processing...' : 'Process Audio'}
    </button>
  );
};
```

### Testing

#### Python Tests
- Use pytest for testing
- Write tests for all new functionality
- Aim for at least 80% code coverage
- Place tests in `tests/` directory

```python
# tests/test_audio_processor.py
import pytest
from backend.audio_processor import AudioProcessor

def test_audio_processor_initialization():
    processor = AudioProcessor()
    assert processor is not None
    assert processor.sample_rate == 16000

def test_audio_processing():
    processor = AudioProcessor()
    test_audio = b"fake_audio_data"
    result = processor.process(test_audio)
    assert isinstance(result, str)
    assert len(result) > 0
```

#### Frontend Tests
- Use Jest and React Testing Library
- Test component behavior, not implementation
- Write integration tests for critical user flows

```javascript
// __tests__/AudioProcessor.test.js
import { render, screen, fireEvent } from '@testing-library/react';
import AudioProcessor from '../components/AudioProcessor';

test('processes audio when button is clicked', async () => {
  const mockOnProcessed = jest.fn();
  render(<AudioProcessor audioData="test" onProcessed={mockOnProcessed} />);
  
  const button = screen.getByText('Process Audio');
  fireEvent.click(button);
  
  await screen.findByText('Processing...');
  expect(mockOnProcessed).toHaveBeenCalled();
});
```

### Documentation

- Update README.md for new features
- Add docstrings to all Python functions
- Include JSDoc comments for JavaScript functions
- Update API documentation when endpoints change
- Add examples for new functionality

### Commit Messages

Use conventional commit format:

```
type(scope): description

[optional body]

[optional footer]
```

Examples:
```
feat(audio): add real-time voice processing
fix(ui): resolve sidebar navigation issue
docs(readme): update installation instructions
test(llm): add unit tests for model loading
```

Types:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

## 🔧 Development Workflow

### 1. Create a Feature Branch
```bash
git checkout -b feature/your-feature-name
```

### 2. Make Changes
- Write code following the style guidelines
- Add tests for new functionality
- Update documentation

### 3. Run Tests and Checks
```bash
# Python
pytest
black --check .
flake8 .

# Frontend
cd frontend
npm test
npm run lint
cd ..
```

### 4. Commit Changes
```bash
git add .
git commit -m "feat(scope): description"
```

### 5. Push and Create Pull Request
```bash
git push origin feature/your-feature-name
```

Then create a pull request on GitHub with:
- Clear description of changes
- Screenshots for UI changes
- Test results
- Any breaking changes

## 🎯 Areas for Contribution

### High Priority
- **Performance Optimization**: Improve response times and memory usage
- **Error Handling**: Better error messages and recovery
- **Testing**: Increase test coverage
- **Documentation**: Improve user guides and API docs

### Medium Priority
- **UI/UX Improvements**: Better user interface and experience
- **New AI Models**: Support for additional LLM models
- **Voice Features**: Enhanced speech recognition
- **Security**: Additional security testing tools

### Low Priority
- **Platform Support**: Linux/Mac compatibility
- **Mobile App**: React Native version
- **Cloud Integration**: Optional cloud features
- **Plugin System**: Extensible architecture

## 🐛 Bug Reports

When reporting bugs, please include:

1. **Environment**: OS, Python version, Node.js version
2. **Steps to Reproduce**: Clear, step-by-step instructions
3. **Expected Behavior**: What should happen
4. **Actual Behavior**: What actually happens
5. **Screenshots/Logs**: Visual evidence and error logs
6. **Additional Context**: Any relevant information

## 💡 Feature Requests

For feature requests:

1. **Clear Description**: What the feature should do
2. **Use Case**: Why this feature is needed
3. **Mockups**: Visual examples if applicable
4. **Priority**: High/Medium/Low importance
5. **Implementation Ideas**: Any technical suggestions

## 📞 Getting Help

- **Issues**: [GitHub Issues](https://github.com/Geniusprabhat/jarvis-2.0/issues)
- **Discussions**: [GitHub Discussions](https://github.com/Geniusprabhat/jarvis-2.0/discussions)
- **Wiki**: [Project Wiki](https://github.com/Geniusprabhat/jarvis-2.0/wiki)

## 🏆 Recognition

Contributors will be recognized in:
- Project README
- Release notes
- Contributor hall of fame
- Special thanks in documentation

## 📄 License

By contributing to Jarvis 2.0, you agree that your contributions will be licensed under the MIT License.

---

**Thank you for contributing to Jarvis 2.0! 🚀**

Your contributions help make this the ultimate AI assistant experience.
