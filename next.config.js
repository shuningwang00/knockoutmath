/** @type {import('next').NextConfig} */
const nextConfig = {
  trailingSlash: true,
  async redirects() {
    return [
      {
        source: "/november-holiday-programmes/",
        destination: "/nov-2026-holiday-math-programme/",
        permanent: true,
      },
      {
        source: "/holiday-math-programme/",
        destination: "/nov-2026-holiday-math-programme/",
        permanent: true,
      },
      {
        source: "/programmes/secondary-ip-math-tuition",
        destination: "/secondary-ip-math-tuition/",
        permanent: true,
      },
      {
        source: "/programmes/secondary-ip-math-tuition/",
        destination: "/secondary-ip-math-tuition/",
        permanent: true,
      },
    ];
  },
  images: {
    remotePatterns: [
      {
        protocol: "https",
        hostname: "images.unsplash.com",
      },
    ],
  },
};

module.exports = nextConfig;
