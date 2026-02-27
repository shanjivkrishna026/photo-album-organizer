/**
 * API Client for communicating with backend
 */
export class APIClient {
    constructor(baseURL) {
        this.baseURL = baseURL;
    }

    async request(method, endpoint, options = {}) {
        const url = `${this.baseURL}${endpoint}`;
        const config = {
            method,
            headers: {
                'Content-Type': 'application/json',
                ...options.headers,
            },
            ...options,
        };

        try {
            const response = await fetch(url, config);
            
            if (!response.ok) {
                const errorData = await response.json().catch(() => ({}));
                throw new Error(errorData.error?.message || `HTTP ${response.status}`);
            }

            if (response.status === 204) {
                return null;
            }

            return await response.json();
        } catch (error) {
            console.error(`API Error: ${method} ${endpoint}`, error);
            throw error;
        }
    }

    // Albums API
    async getAlbums() {
        const result = await this.request('GET', '/api/albums');
        return result.data || [];
    }

    async reorderAlbum(albumId, newDisplayOrder) {
        return this.request('POST', `/api/albums/${albumId}/reorder`, {
            body: JSON.stringify({ new_display_order: newDisplayOrder }),
        });
    }

    async getAlbumDetails(albumId) {
        return this.request('GET', `/api/albums/${albumId}`);
    }

    // Photos API
    async getPhotos(albumId, limit = 50, offset = 0) {
        const result = await this.request('GET', `/api/albums/${albumId}/photos?limit=${limit}&offset=${offset}`);
        return result;
    }

    async getPhotoDetails(photoId) {
        const result = await this.request('GET', `/api/photos/${photoId}`);
        return result.data;
    }

    async deletePhoto(photoId) {
        return this.request('DELETE', `/api/photos/${photoId}`);
    }

    // Import API
    async importPhotos(files) {
        const formData = new FormData();
        files.forEach((file) => {
            formData.append('files', file);
        });

        const url = `${this.baseURL}/api/import`;
        try {
            const response = await fetch(url, {
                method: 'POST',
                body: formData,
            });

            if (!response.ok) {
                const errorData = await response.json().catch(() => ({}));
                throw new Error(errorData.error?.message || `HTTP ${response.status}`);
            }

            return await response.json();
        } catch (error) {
            console.error('Import Error:', error);
            throw error;
        }
    }

    // File serving endpoints
    getThumbnailUrl(photoId) {
        return `${this.baseURL}/thumbnails/${photoId}.jpg`;
    }

    getPreviewUrl(photoId) {
        return `${this.baseURL}/previews/${photoId}_preview.jpg`;
    }

    getPhotoUrl(photoId) {
        return `${this.baseURL}/photos/${photoId}.jpg`;
    }
}
