import axios from 'axios';

const apiClient = axios.create({
  baseURL: '/api/v1',
});

// Request interceptor to handle FormData properly
apiClient.interceptors.request.use(
  (config) => {
    if (config.data instanceof FormData) {
      // Let axios set the correct Content-Type with boundary
      delete config.headers['Content-Type'];
    } else if (!config.headers['Content-Type']) {
      config.headers['Content-Type'] = 'application/json';
    }
    return config;
  }
);

// Response interceptor for consistent error handling
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    const message = error.response?.data?.message || 'An error occurred';
    return Promise.reject(new Error(message));
  }
);

export default apiClient;
