/**
 * Main album list component
 */
import { AlbumTile } from './album-tile.js';
import { PhotoGrid } from './photo-grid.js';
import { Lightbox } from './lightbox.js';
import { logger } from '../utils/logger.js';

export class AlbumList {
    constructor(container, apiClient) {
        this.container = container;
        this.apiClient = apiClient;
        this.albums = [];
        this.currentAlbumId = null;
        this.isLoading = false;
    }

    async render() {
        this.isLoading = true;
        this.container.innerHTML = '<div class="spinner"></div>';

        try {
            const groupedAlbums = await this.apiClient.getAlbums();
            
            if (!groupedAlbums || groupedAlbums.length === 0) {
                this.container.innerHTML = `
                    <div style="text-align: center; padding: 40px;">
                        <p>No albums found. Import photos to get started!</p>
                    </div>
                `;
                return;
            }

            this.albums = groupedAlbums;
            await this.renderAlbumGrid();
        } catch (error) {
            logger.error('Failed to load albums', error);
            this.container.innerHTML = `
                <div class="error-message">
                    <p>Failed to load albums</p>
                    <p>${error.message}</p>
                </div>
            `;
        } finally {
            this.isLoading = false;
        }
    }

    async renderAlbumGrid() {
        const html = this.albums.map(group => this.renderDateGroup(group)).join('');
        this.container.innerHTML = html;

        // Attach event listeners to album tiles
        document.querySelectorAll('.album-tile').forEach(element => {
            element.addEventListener('click', (e) => {
                const albumId = e.currentTarget.dataset.albumId;
                this.openAlbum(albumId);
            });
        });
    }

    renderDateGroup(group) {
        const monthYear = new Date(group.date_group.year, group.date_group.month - 1).toLocaleDateString(
            'en-US',
            { year: 'numeric', month: 'long' }
        );

        const albumsHtml = group.albums
            .map(album => `
                <div class="album-tile" data-album-id="${album.id}" draggable="true">
                    <div class="album-tile-image">
                        ${album.thumbnail_path ? `<img src="${this.apiClient.getThumbnailUrl(album.thumbnail_path.split('/').pop().split('.')[0])}" alt="${album.name}" />` : '<div class="album-tile-empty">📷</div>'}
                    </div>
                    <div class="album-tile-info">
                        <h3>${album.name}</h3>
                        <p>${album.photo_count} photo${album.photo_count !== 1 ? 's' : ''}</p>
                    </div>
                </div>
            `)
            .join('');

        return `
            <section class="date-group">
                <h2 class="date-group-header">${monthYear}</h2>
                <div class="album-grid">
                    ${albumsHtml}
                </div>
            </section>
        `;
    }

    async openAlbum(albumId) {
        this.currentAlbumId = albumId;
        const album = this.findAlbum(albumId);
        if (!album) return;

        // Create overlay
        const overlay = document.createElement('div');
        overlay.className = 'album-view-overlay';
        overlay.innerHTML = `
            <div class="album-view-container">
                <button class="close-button" aria-label="Close album">×</button>
                <h2>${album.name}</h2>
                <div id="photo-grid-container"></div>
            </div>
        `;
        document.body.appendChild(overlay);

        // Close button
        overlay.querySelector('.close-button').addEventListener('click', () => {
            overlay.remove();
            this.currentAlbumId = null;
        });

        // Close on background click
        overlay.addEventListener('click', (e) => {
            if (e.target === overlay) {
                overlay.remove();
                this.currentAlbumId = null;
            }
        });

        // Render photo grid
        const photoGrid = new PhotoGrid(
            overlay.querySelector('#photo-grid-container'),
            this.apiClient,
            albumId
        );
        await photoGrid.render();
    }

    findAlbum(albumId) {
        for (const group of this.albums) {
            const album = group.albums.find(a => a.id === albumId);
            if (album) return album;
        }
        return null;
    }

    async refreshAlbums() {
        await this.render();
    }
}
