/**
 * Import modal component
 */
import { ErrorHandler } from '../utils/error-handler.js';
import { logger } from '../utils/logger.js';

export class ImportModal {
    constructor(container, apiClient, albumList) {
        this.container = container;
        this.apiClient = apiClient;
        this.albumList = albumList;
        this.selectedFiles = [];

        // Setup event listeners
        const importArea = document.getElementById('import-area');
        const fileInput = document.getElementById('file-input');
        const closeBtn = this.container.querySelector('.close');
        const importCloseBtn = document.getElementById('import-close-btn');

        // Drag and drop
        importArea.addEventListener('dragover', (e) => {
            e.preventDefault();
            importArea.style.backgroundColor = '#f0f0f0';
        });

        importArea.addEventListener('dragleave', () => {
            importArea.style.backgroundColor = '';
        });

        importArea.addEventListener('drop', (e) => {
            e.preventDefault();
            importArea.style.backgroundColor = '';
            const files = Array.from(e.dataTransfer.files);
            this.selectedFiles = files.filter(f => f.type.startsWith('image/'));
            fileInput.files = e.dataTransfer.files;
            this.updateFileCount();
        });

        // Click to select
        importArea.addEventListener('click', () => {
            fileInput.click();
        });

        fileInput.addEventListener('change', (e) => {
            this.selectedFiles = Array.from(e.target.files);
            this.updateFileCount();
        });

        // Close handlers
        closeBtn.addEventListener('click', () => {
            this.close();
        });

        importCloseBtn.addEventListener('click', () => {
            this.close();
        });

        // Close on background click
        this.container.addEventListener('click', (e) => {
            if (e.target === this.container) {
                this.close();
            }
        });
    }

    open() {
        this.container.style.display = 'flex';
        this.selectedFiles = [];
        document.getElementById('file-input').value = '';
        document.getElementById('import-area').style.display = 'block';
        document.getElementById('import-progress').style.display = 'none';
        document.getElementById('import-results').style.display = 'none';
        document.getElementById('import-close-btn').style.display = 'none';
    }

    close() {
        this.container.style.display = 'none';
        this.selectedFiles = [];
    }

    updateFileCount() {
        const area = document.getElementById('import-area');
        if (this.selectedFiles.length > 0) {
            area.innerHTML = `
                <p>${this.selectedFiles.length} file${this.selectedFiles.length !== 1 ? 's' : ''} selected</p>
                <button class="btn btn-primary" style="margin-top: 10px;">Import Photos</button>
            `;
            area.querySelector('button').addEventListener('click', () => {
                this.startImport();
            });
        } else {
            area.innerHTML = '<p>Drag photos here or click to select</p>';
        }
    }

    async startImport() {
        if (this.selectedFiles.length === 0) return;

        document.getElementById('import-area').style.display = 'none';
        const progressDiv = document.getElementById('import-progress');
        progressDiv.style.display = 'block';

        try {
            const result = await this.apiClient.importPhotos(this.selectedFiles);

            document.getElementById('import-progress').style.display = 'none';
            this.showResults(result);

            // Refresh album list
            await this.albumList.refreshAlbums();
        } catch (error) {
            logger.error('Import failed', error);
            ErrorHandler.showError(`Import failed: ${error.message}`);
            document.getElementById('import-progress').style.display = 'none';
            document.getElementById('import-area').style.display = 'block';
        }
    }

    showResults(result) {
        const resultsList = document.getElementById('import-results-list');
        const resultsDiv = document.getElementById('import-results');

        const html = result.data.results
            .map(item => `
                <div style="padding: 10px; margin: 5px 0; border-left: 3px solid ${item.status === 'success' ? '#00aa00' : '#cc0000'};">
                    <strong>${item.filename}</strong>: ${item.status === 'success' ? '✓ Imported' : '✗ Failed'}
                    ${item.error_message ? `<p>${item.error_message}</p>` : ''}
                </div>
            `)
            .join('');

        resultsList.innerHTML = html;
        resultsDiv.style.display = 'block';
        document.getElementById('import-close-btn').style.display = 'block';

        const stats = result.data;
        ErrorHandler.showSuccess(`Imported ${stats.imported} of ${stats.total} photos`);
    }
}
