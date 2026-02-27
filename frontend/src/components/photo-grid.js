/**
 * Photo grid component for displaying photos within an album
 */
import { logger } from '../utils/logger.js';

export class PhotoGrid {
    constructor(container, apiClient, albumId) {
        this.container = container;
        this.apiClient = apiClient;
        this.albumId = albumId;
        this.photos = [];
        this.totalPhotos = 0;
        this.limit = 50;
        this.offset = 0;
        this.isLoading = false;
        this.virtualScrollHandler = null;
    }

    async render() {
        this.isLoading = true;
        this.container.innerHTML = '<div class="spinner"></div>';

        try {
            const result = await this.apiClient.getPhotos(this.albumId, this.limit, this.offset);
            this.photos = result.data || [];
            this.totalPhotos = result.meta.total;

            this.renderPhotos();
            this.setupVirtualScroll();
        } catch (error) {
            logger.error('Failed to load photos', error);
            this.container.innerHTML = `<p>Failed to load photos: ${error.message}</p>`;
        } finally {
            this.isLoading = false;
        }
    }

    renderPhotos() {
        const html = `
            <div class="photo-grid" id="photo-grid">
                ${this.photos.map(photo => `
                    <div class="photo-tile" data-photo-id="${photo.id}">
                        <img src="${this.apiClient.getThumbnailUrl(photo.id)}" alt="${photo.filename}" loading="lazy" />
                        <p class="photo-title">${photo.filename}</p>
                    </div>
                `).join('')}
            </div>
            <div id="photo-grid-sentinel"></div>
        `;

        this.container.innerHTML = html;

        // Add click listeners for photos
        document.querySelectorAll('.photo-tile').forEach(tile => {
            tile.addEventListener('click', (e) => {
                const photoId = e.currentTarget.dataset.photoId;
                this.openLightbox(photoId);
            });
        });
    }

    setupVirtualScroll() {
        const sentinel = document.getElementById('photo-grid-sentinel');
        if (!sentinel) return;

        const observer = new IntersectionObserver(async (entries) => {
            if (entries[0].isIntersecting && !this.isLoading && this.photos.length < this.totalPhotos) {
                this.offset += this.limit;
                await this.loadMore();
            }
        }, { threshold: 0.5 });

        observer.observe(sentinel);
        this.virtualScrollHandler = observer;
    }

    async loadMore() {
        this.isLoading = true;
        try {
            const result = await this.apiClient.getPhotos(this.albumId, this.limit, this.offset);
            const newPhotos = result.data || [];
            this.photos.push(...newPhotos);

            const grid = document.getElementById('photo-grid');
            newPhotos.forEach(photo => {
                const tile = document.createElement('div');
                tile.className = 'photo-tile';
                tile.dataset.photoId = photo.id;
                tile.innerHTML = `
                    <img src="${this.apiClient.getThumbnailUrl(photo.id)}" alt="${photo.filename}" loading="lazy" />
                    <p class="photo-title">${photo.filename}</p>
                `;
                tile.addEventListener('click', (e) => {
                    const photoId = e.currentTarget.dataset.photoId;
                    this.openLightbox(photoId);
                });
                grid.appendChild(tile);
            });
        } catch (error) {
            logger.error('Failed to load more photos', error);
        } finally {
            this.isLoading = false;
        }
    }

    openLightbox(photoId) {
        // Dispatch custom event that main app can listen to
        window.dispatchEvent(new CustomEvent('openLightbox', { detail: { photoId } }));
    }
}
