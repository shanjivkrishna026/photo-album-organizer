/**
 * Client-side logging
 */
const LogLevel = {
    DEBUG: 0,
    INFO: 1,
    WARN: 2,
    ERROR: 3,
};

class Logger {
    constructor(level = LogLevel.INFO) {
        this.level = level;
    }

    debug(message, data) {
        if (this.level <= LogLevel.DEBUG) {
            console.debug(`[DEBUG] ${message}`, data);
        }
    }

    info(message, data) {
        if (this.level <= LogLevel.INFO) {
            console.info(`[INFO] ${message}`, data);
        }
    }

    warn(message, data) {
        if (this.level <= LogLevel.WARN) {
            console.warn(`[WARN] ${message}`, data);
        }
    }

    error(message, data) {
        if (this.level <= LogLevel.ERROR) {
            console.error(`[ERROR] ${message}`, data);
        }
    }
}

export const logger = new Logger(LogLevel.INFO);
