const { defineConfig } = require('@playwright/test');

module.exports = defineConfig({
  use: { baseURL: 'http://localhost:3100' },
  webServer: {
    command: 'node may_chu.js',
    env: { PORT: '3100' },
    url: 'http://localhost:3100',
    reuseExistingServer: false,
  },
});
