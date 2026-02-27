/**
 * Main application entry point
 */
import { AlbumList } from './components/album-list.js';
import { ImportModal } from './components/import-modal.js';
import { Lightbox } from './components/lightbox.js';
import { APIClient } from './services/api-client.js';
import { logger } from './utils/logger.js';

// Initialize API client
const apiClient = new APIClient('http://localhost:8000');

// Initialize components
let albumList, importModal, lightbox;

// Initialize app
async function init() {
    logger.info('Initializing photo album organizer...');
    try {
        albumList = new AlbumList(document.getElementById('content'), apiClient);
        importModal = new ImportModal(document.getElementById('import-modal'), apiClient, albumList);
        lightbox = new Lightbox(document.getElementById('lightbox'), apiClient);

        // Setup event listeners
        document.getElementById('import-btn').addEventListener('click', () => {
            importModal.open();
        });

        // Listen for album updates
        window.addEventListener('albumsUpdated', () => {
            albumList.refreshAlbums();
        });

        await albumList.render();
        logger.info('App initialized successfully');
    } catch (error) {
        logger.error('Failed to initialize app', error);
        document.getElementById('content').innerHTML = `
            <div class="error-message">
                <p>Failed to load albums. Please refresh the page.</p>
                <p>${error.message}</p>
            </div>
        `;
    }
}

// Start app
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
} else {
    init();
}
