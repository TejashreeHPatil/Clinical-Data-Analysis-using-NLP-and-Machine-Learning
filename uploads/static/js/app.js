// Clinical Text Analyzer JavaScript

document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Handle file upload form
    const uploadForm = document.getElementById('uploadForm');
    if (uploadForm) {
        uploadForm.addEventListener('submit', function(e) {
            const fileInput = document.getElementById('file');
            const uploadBtn = document.getElementById('uploadBtn');
            
            if (fileInput.files.length > 0) {
                // Show loading modal
                const loadingModal = new bootstrap.Modal(document.getElementById('loadingModal'));
                loadingModal.show();
                
                // Disable upload button
                uploadBtn.disabled = true;
                uploadBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Processing...';
            }
        });
    }

    // File input change handler
    const fileInput = document.getElementById('file');
    if (fileInput) {
        fileInput.addEventListener('change', function(e) {
            const file = e.target.files[0];
            if (file) {
                // Validate file size (16MB limit)
                const maxSize = 16 * 1024 * 1024; // 16MB
                if (file.size > maxSize) {
                    alert('File size too large. Please select a file smaller than 16MB.');
                    e.target.value = '';
                    return;
                }
                
                // Validate file type
                const allowedTypes = ['image/png', 'image/jpeg', 'image/jpg', 'image/gif', 'image/bmp', 'image/tiff'];
                if (!allowedTypes.includes(file.type)) {
                    alert('Invalid file type. Please select an image file (PNG, JPG, JPEG, GIF, BMP, TIFF).');
                    e.target.value = '';
                    return;
                }
                
                // Show file info
                showFileInfo(file);
            }
        });
    }
});

// Show file information
function showFileInfo(file) {
    const fileInfo = document.createElement('div');
    fileInfo.className = 'alert alert-info mt-2';
    fileInfo.innerHTML = `
        <i class="fas fa-file-image me-2"></i>
        <strong>Selected:</strong> ${file.name} (${formatFileSize(file.size)})
    `;
    
    // Remove existing file info
    const existingInfo = document.querySelector('.alert-info');
    if (existingInfo && existingInfo.innerHTML.includes('Selected:')) {
        existingInfo.remove();
    }
    
    // Insert after file input
    const fileInput = document.getElementById('file');
    fileInput.parentNode.insertBefore(fileInfo, fileInput.nextSibling);
}

// Format file size
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

// Toggle raw text visibility
function toggleRawText() {
    const rawTextSection = document.getElementById('rawTextSection');
    const toggleBtn = document.getElementById('toggleRawTextBtn');
    const icon = toggleBtn.querySelector('i');
    
    if (rawTextSection.style.display === 'none') {
        rawTextSection.style.display = 'block';
        toggleBtn.innerHTML = '<i class="fas fa-eye-slash me-1"></i>Hide Raw Text';
        icon.className = 'fas fa-eye-slash me-1';
    } else {
        rawTextSection.style.display = 'none';
        toggleBtn.innerHTML = '<i class="fas fa-eye me-1"></i>Show Raw Text';
        icon.className = 'fas fa-eye me-1';
    }
}

// Copy text to clipboard
function copyToClipboard(elementId) {
    const element = document.getElementById(elementId);
    const text = element.textContent || element.innerText;
    
    navigator.clipboard.writeText(text).then(function() {
        showToast('Text copied to clipboard!', 'success');
    }).catch(function(err) {
        console.error('Could not copy text: ', err);
        showToast('Failed to copy text', 'error');
    });
}

// Print analysis
function printAnalysis() {
    const analysisContent = document.getElementById('analysis-content');
    const extractedText = document.getElementById('extracted-text');
    
    const printWindow = window.open('', '_blank');
    printWindow.document.write(`
        <html>
            <head>
                <title>Clinical Text Analysis Report</title>
                <style>
                    body { font-family: Arial, sans-serif; margin: 20px; }
                    .header { text-align: center; margin-bottom: 30px; }
                    .section { margin-bottom: 30px; }
                    .section h2 { color: #007bff; border-bottom: 2px solid #007bff; padding-bottom: 5px; }
                    .extracted-text { background-color: #f8f9fa; padding: 15px; border-radius: 5px; white-space: pre-wrap; font-family: monospace; }
                    .analysis { line-height: 1.6; }
                    .disclaimer { background-color: #fff3cd; padding: 15px; border-radius: 5px; margin-top: 30px; }
                </style>
            </head>
            <body>
                <div class="header">
                    <h1>Clinical Text Analysis Report</h1>
                    <p>Generated on: ${new Date().toLocaleString()}</p>
                </div>
                
                <div class="section">
                    <h2>Extracted Text</h2>
                    <div class="extracted-text">${extractedText.textContent}</div>
                </div>
                
                <div class="section">
                    <h2>AI Analysis</h2>
                    <div class="analysis">${analysisContent.innerHTML.replace(/<br>/g, '\n')}</div>
                </div>
                
                <div class="disclaimer">
                    <h3>Disclaimer</h3>
                    <p>This analysis is generated by AI and is for informational purposes only. It should not be considered as medical advice, diagnosis, or treatment recommendation. Always consult with qualified healthcare professionals for proper medical guidance.</p>
                </div>
            </body>
        </html>
    `);
    printWindow.document.close();
    printWindow.print();
}

// Share results
function shareResults() {
    if (navigator.share) {
        const analysisContent = document.getElementById('analysis-content');
        navigator.share({
            title: 'Clinical Text Analysis Results',
            text: analysisContent.textContent.substring(0, 200) + '...',
            url: window.location.href
        });
    } else {
        // Fallback: copy to clipboard
        copyToClipboard('analysis-content');
    }
}

// Save as PDF (placeholder function)
function saveAsPDF() {
    showToast('PDF export feature coming soon!', 'info');
}

// Export to text
function exportToText() {
    const analysisContent = document.getElementById('analysis-content');
    const extractedText = document.getElementById('extracted-text');
    
    const exportContent = `Clinical Text Analysis Report
Generated on: ${new Date().toLocaleString()}

=== EXTRACTED TEXT ===
${extractedText.textContent}

=== AI ANALYSIS ===
${analysisContent.textContent}

=== DISCLAIMER ===
This analysis is generated by AI and is for informational purposes only. It should not be considered as medical advice, diagnosis, or treatment recommendation. Always consult with qualified healthcare professionals for proper medical guidance.`;
    
    const blob = new Blob([exportContent], { type: 'text/plain' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `clinical_analysis_${new Date().toISOString().split('T')[0]}.txt`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    window.URL.revokeObjectURL(url);
    
    showToast('Text file exported successfully!', 'success');
}

// Show API information
function showAPIInfo() {
    const apiInfo = `
API Endpoint: /api/analyze
Method: POST
Content-Type: application/json

Request Body:
{
    "text": "Your extracted text here"
}

Response:
{
    "analysis": "AI analysis results",
    "status": "success"
}

Example using curl:
curl -X POST http://localhost:5000/api/analyze \\
  -H "Content-Type: application/json" \\
  -d '{"text": "Your medical text here"}'
    `;
    
    // Create modal for API info
    const modalHtml = `
        <div class="modal fade" id="apiInfoModal" tabindex="-1">
            <div class="modal-dialog modal-lg">
                <div class="modal-content">
                    <div class="modal-header">
                        <h5 class="modal-title">
                            <i class="fas fa-code me-2"></i>
                            API Information
                        </h5>
                        <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                    </div>
                    <div class="modal-body">
                        <pre class="bg-light p-3 rounded">${apiInfo}</pre>
                    </div>
                    <div class="modal-footer">
                        <button type="button" class="btn btn-primary" onclick="copyApiInfo()">
                            <i class="fas fa-copy me-2"></i>
                            Copy API Info
                        </button>
                        <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Close</button>
                    </div>
                </div>
            </div>
        </div>
    `;
    
    // Remove existing modal if any
    const existingModal = document.getElementById('apiInfoModal');
    if (existingModal) {
        existingModal.remove();
    }
    
    // Add modal to body
    document.body.insertAdjacentHTML('beforeend', modalHtml);
    
    // Show modal
    const modal = new bootstrap.Modal(document.getElementById('apiInfoModal'));
    modal.show();
}

// Copy API info
function copyApiInfo() {
    const apiInfo = document.querySelector('#apiInfoModal pre').textContent;
    navigator.clipboard.writeText(apiInfo).then(function() {
        showToast('API information copied to clipboard!', 'success');
    });
}

// Show toast notification
function showToast(message, type = 'info') {
    const toastContainer = document.getElementById('toast-container') || createToastContainer();
    
    const toastId = 'toast-' + Date.now();
    const toastHtml = `
        <div class="toast" id="${toastId}" role="alert" aria-live="assertive" aria-atomic="true">
            <div class="toast-header">
                <i class="fas fa-${getToastIcon(type)} text-${type === 'error' ? 'danger' : type} me-2"></i>
                <strong class="me-auto">Clinical Analyzer</strong>
                <small class="text-muted">just now</small>
                <button type="button" class="btn-close" data-bs-dismiss="toast"></button>
            </div>
            <div class="toast-body">
                ${message}
            </div>
        </div>
    `;
    
    toastContainer.insertAdjacentHTML('beforeend', toastHtml);
    
    const toastElement = document.getElementById(toastId);
    const toast = new bootstrap.Toast(toastElement);
    toast.show();
    
    // Remove toast element after it's hidden
    toastElement.addEventListener('hidden.bs.toast', function() {
        toastElement.remove();
    });
}

// Create toast container
function createToastContainer() {
    const container = document.createElement('div');
    container.id = 'toast-container';
    container.className = 'toast-container position-fixed top-0 end-0 p-3';
    container.style.zIndex = '1055';
    document.body.appendChild(container);
    return container;
}

// Get toast icon based on type
function getToastIcon(type) {
    const icons = {
        'success': 'check-circle',
        'error': 'exclamation-circle',
        'warning': 'exclamation-triangle',
        'info': 'info-circle'
    };
    return icons[type] || 'info-circle';
}

// Auto-hide alerts after 5 seconds
document.addEventListener('DOMContentLoaded', function() {
    const alerts = document.querySelectorAll('.alert:not(.alert-permanent)');
    alerts.forEach(function(alert) {
        setTimeout(function() {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 5000);
    });
});
