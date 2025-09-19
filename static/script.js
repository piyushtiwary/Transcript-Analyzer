async function analyzeSentence() {
	const sentenceInput = document.getElementById('sentenceInput');
	const resultsDiv = document.getElementById('results');
	const errorDiv = document.getElementById('error');
	const summaryDiv = document.getElementById('summary');
	const sentimentSpan = document.getElementById('sentiment');
	const analyzeBtn = document.getElementById('analyzeBtn');

	const sentence = sentenceInput.value.trim();

	// Hide previous results and errors
	resultsDiv.style.display = 'none';
	errorDiv.style.display = 'none';

	// Validate input
	if (!sentence) {
		showError('Please enter a sentence to process.');
		return;
	}

	// Save original text if not already saved (fallback)
	if (!analyzeBtn.dataset.originalText) {
		analyzeBtn.dataset.originalText = analyzeBtn.textContent;
	}

	// Disable button and show loading state
	analyzeBtn.disabled = true;
	analyzeBtn.textContent = 'Processing...';

	try {
		// Send request to Flask backend
		const response = await fetch('/analyze', {
			method: 'POST',
			headers: {
				'Content-Type': 'application/json',
			},
			body: JSON.stringify({ sentence })
		});

		if (!response.ok) {
			throw new Error(`HTTP error! status: ${response.status}`);
		}

		const data = await response.json();

		// Update results (use empty string fallback)
		summaryDiv.textContent = data.summary ?? '';
		sentimentSpan.textContent = data.sentiment ?? 'neutral';

		// Show results
		resultsDiv.style.display = 'block';

	} catch (error) {
		console.error('Error:', error);
		showError('An error occurred while processing the sentence. Please try again.');
	} finally {
		// Reset button text and state
		analyzeBtn.disabled = false;
		analyzeBtn.textContent = analyzeBtn.dataset.originalText || 'Analyze Sentence';
	}
}

function showError(message) {
	const errorDiv = document.getElementById('error');
	errorDiv.textContent = message;
	errorDiv.style.display = 'block';
}

// Allow Enter key to trigger analysis (without Shift)
document.addEventListener('DOMContentLoaded', function () {
	const sentenceInput = document.getElementById('sentenceInput');

	sentenceInput.addEventListener('keypress', function (event) {
		if (event.key === 'Enter' && !event.shiftKey) {
			event.preventDefault();
			analyzeSentence();
		}
	});
});
