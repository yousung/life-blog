import { getCollection } from 'astro:content';
import { CATEGORY_LABELS, SITE_URL } from '../consts';
import { getPublishedPosts } from '../utils/posts';

type Post = ReturnType<typeof getPublishedPosts>[number];

const lastmodOf = (post: Post) => (post.data.updatedDate ?? post.data.date).getTime();
// 목록·정적 페이지의 lastmod는 빌드 시각이 아니라 실제로 가장 최근에 바뀐 글 날짜다.
const latest = (posts: Post[]) => new Date(Math.max(...posts.map(lastmodOf))).toISOString();

export async function GET() {
  const posts = getPublishedPosts(await getCollection('posts'));
  const siteLastmod = latest(posts);

  const urls = [
    ...['/', '/programs/', '/categories/', '/about/'].map((path) => ({ loc: `${SITE_URL}${path}`, lastmod: siteLastmod })),
    // 글 0개 카테고리는 noindex라서 넣지 않는다.
    ...Object.keys(CATEGORY_LABELS).flatMap((key) => {
      const inCategory = posts.filter((post) => post.data.category === key);
      return inCategory.length > 0 ? [{ loc: `${SITE_URL}/categories/${key}/`, lastmod: latest(inCategory) }] : [];
    }),
    ...posts.map((post) => ({
      loc: `${SITE_URL}/posts/${post.data.slug}/`,
      lastmod: (post.data.updatedDate ?? post.data.date).toISOString()
    }))
  ];

  const body = `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
${urls.map((url) => `  <url>\n    <loc>${url.loc}</loc>\n    <lastmod>${url.lastmod}</lastmod>\n  </url>`).join('\n')}
</urlset>`;

  return new Response(body, { headers: { 'Content-Type': 'application/xml; charset=utf-8' } });
}
