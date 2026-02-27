/**
 * Error handler for UI
 */
export class ErrorHandler {
    static showError(message, duration = 5000) {
        const errorDiv = document.createElement('div');
        errorDiv.className = 'error-message';
        errorDiv.innerHTML = `<p>${message}</p>`;
        
        document.body.appendChild(errorDiv);
        
        if (duration > 0) {
            setTimeout(() => {
                errorDiv.remove();
            }, duration);
        }
        
        return errorDiv;
    }

    static showSuccess(message, duration = 3000) {
        const successDiv = document.createElement('div');
        successDiv.className = 'success-message';
        successDiv.innerHTML = `<p>${message}</p>`;
        
        document.body.appendChild(successDiv);
        
        if (duration > 0) {
            setTimeout(() => {
                successDiv.remove();
            }, duration);
        }
        
        return successDiv;
    }

    static showWarning(message, duration = 4000) {
        const warningDiv = document.createElement('div');
        warningDiv.className = 'warning-message';
        warningDiv.style.cssText = `
            background-color: #ffe0b3;
            border: 1px solid #ffc266;
            color: #9a6400;
            padding: 20px;
            border-radius: 4px;
            margin: 20px 0;
        `;
        warningDiv.innerHTML = `<p>${message}</p>`;
        
        document.body.appendChild(warningDiv);
        
        if (duration > 0) {
            setTimeout(() => {
                warningDiv.remove();
            }, duration);
        }
        
        return warningDiv;
    }
}
