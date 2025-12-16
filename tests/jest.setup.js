// Jest setup for DOM testing

// Mock fetch globally
global.fetch = jest.fn();

// Mock Notification API
global.Notification = class {
    constructor(title, options) {
        this.title = title;
        this.options = options;
    }

    static requestPermission() {
        return Promise.resolve('granted');
    }
};

Object.defineProperty(window, 'Notification', {
    value: global.Notification
});

// Mock Audio
global.Audio = jest.fn().mockImplementation(() => ({
    play: jest.fn().mockResolvedValue()
}));