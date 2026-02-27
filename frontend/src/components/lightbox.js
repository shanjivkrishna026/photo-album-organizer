/**
 * Lightbox component for viewing photo details
 */
import { ErrorHandler } from '../utils/error-handler.js';
import { logger } from '../utils/logger.js';

export class Lightbox {
    constructor(container, apiClient) {
        this.container = container;
        this.apiClient = apiClient;
        this.currentPhotoId = null;

        // Listen for lightbox open events
        window.addEventListener('openLightbox', (e) => {
            this.open(e.detail.photoId);
        });

        // Close button
        this.container.querySelector('.lightbox-close').addEventListener('click', () => {
            this.close();
        });

        // Delete button
        this.container.querySelector('#lightbox-delete').addEventListener('click', () => {
            this.deletePhoto();
        });

        // Download button
        this.container.querySelector('#lightbox-download').addEventListener('click', () => {
            this.downloadPhoto();
        });

        // Close on background click
        this.container.addEventListener('click', (e) => {
            if (e.target === this.container) {
                this.close();
            }
        });
    }

    async open(photoId) {
        this.currentPhotoId = photoId;

        try {
            const photo = await this.apiClient.getPhotoDetails(photoId);
            const img = this.container.querySelector('#lightbox-image');
            img.src = this.apiClient.getPreviewUrl(photoId);

            const filename = this.container.querySelector('#lightbox-filename');
            filename.textContent = photo.filename;

            const date = this.container.querySelector('#lightbox-date');
            const dateObj = new Date(photo.date_taken);
            date.textContent = `Taken: ${dateObj.toLocaleDateString('en-US', {
                year: 'numeric',
                month: 'short',
                day: 'numeric',
                hour: '2-digit',
                minute: '2-digit',
            })}`;

            this.container.style.display = 'flex';
        } catch (error) {
            logger.error('Failed to open lightbox', error);
            ErrorHandler.showError('Failed to load photo');
        }
    }

    close() {
        this.container.style.display = 'none';
        this.currentPhotoId = null;
    }

    async deletePhoto() {
        if (!this.currentPhotoId) return;

        if (!confirm('Are you sure you want to delete this photo?')) return;

        try {
            await this.apiClient.deletePhoto(this.currentPhotoId);
            ErrorHandler.showSuccess('Photo deleted');
            this.close();

            // Dispatch event to refresh album list
            window.dispatchEvent(new Event('albumsUpdated'));
        } catch (error) {
            logger.error('Failed to delete photo', error);
            ErrorHandler.showError('Failed to delete photo');
        }
    }

    downloadPhoto() {
        if (!this.currentPhotoId) return;

        const link = document.createElement('a');
        link.href = this.apiClient.getPhotoUrl(this.currentPhotoId);
        link.download = '';
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
    }
}
