// Ứng dụng đặt sân thu nhỏ, chỉ để minh họa kiểm thử hai vai trò.
// Không dùng cho hệ thống thật: mật khẩu và phiên nằm trong bộ nhớ.
const http = require('node:http');
const { randomUUID } = require('node:crypto');

const NGUOI = {
  khach_a: { mk: 'thu-a', vai: 'khach' },
  khach_b: { mk: 'thu-b', vai: 'khach' },
  quan_tri: { mk: 'thu-qt', vai: 'quan_tri' },
};
const TEN = { cho: 'Chờ xác nhận', xac_nhan: 'Đã xác nhận' };

function tao() {
  const phien = new Map(), dat = [];
  const trang = (than) => `<!doctype html><html lang="vi"><meta charset="utf-8">
<title>Đặt sân</title><body>${than}</body></html>`;

  return http.createServer(async (req, res) => {
    const ma = /phien=([^;]+)/.exec(req.headers.cookie || '')?.[1];
    const toi = phien.get(ma);
    let than = '';
    for await (const c of req) than += c;
    const f = new URLSearchParams(than);
    const gui = (so, html, h = {}) => {
      res.writeHead(so, { 'content-type': 'text/html; charset=utf-8', ...h });
      res.end(trang(html));
    };
    const ve = (den, h = {}) => { res.writeHead(303, { location: den, ...h }); res.end(); };
    const duong = `${req.method} ${req.url}`;

    if (duong === 'POST /dang-nhap') {
      const n = NGUOI[f.get('ten')];
      if (!n || n.mk !== f.get('mk')) return gui(401, '<p role="alert">Sai tài khoản</p>');
      const m = randomUUID();
      phien.set(m, { ten: f.get('ten'), vai: n.vai });
      return ve('/', { 'set-cookie': `phien=${m}; HttpOnly; SameSite=Lax; Path=/` });
    }
    if (!toi) return gui(200, `<form method="post" action="/dang-nhap">
<label>Tên <input name="ten"></label> <label>Mật khẩu <input name="mk" type="password"></label>
<button>Đăng nhập</button></form>`);
    if (duong === 'POST /dat' && toi.vai === 'khach') {
      if (!/^\d\d:00$/.test(f.get('gio') || '')) return gui(400, '<p role="alert">Giờ không hợp lệ</p>');
      dat.push({ id: dat.length + 1, chu: toi.ten, gio: f.get('gio'), tt: 'cho' });
      return ve(`/dat/${dat.length}`);
    }
    const m = /^(GET|POST) \/dat\/(\d+)(\/xac-nhan)?$/.exec(duong);
    const d = m && dat[m[2] - 1];
    // Lượt đặt của người khác: trả 404 như khi không tồn tại.
    if (!m && duong !== 'GET /') return gui(404, '<p>Không tìm thấy</p>');
    if (m && (!d || (toi.vai === 'khach' && d.chu !== toi.ten))) return gui(404, '<p>Không tìm thấy</p>');
    if (m && m[1] === 'POST') {
      if (!m[3] || toi.vai !== 'quan_tri') return gui(404, '<p>Không tìm thấy</p>');
      d.tt = 'xac_nhan';
      return ve(`/dat/${d.id}`);
    }
    const nut = d && toi.vai === 'quan_tri' && d.tt === 'cho'
      ? `<form method="post" action="/dat/${d.id}/xac-nhan"><button>Xác nhận</button></form>` : '';
    if (d) return gui(200, `<h1>Lượt đặt ${d.id}</h1><p>Giờ: ${d.gio}</p>
<p role="status">${TEN[d.tt]}</p>${nut}`);
    return gui(200, toi.vai === 'khach'
      ? `<h1>Xin chào ${toi.ten}</h1><form method="post" action="/dat">
<label>Giờ <input name="gio" value="18:00"></label><button>Gửi yêu cầu</button></form>`
      : `<h1>Quản trị</h1><ul>${dat.map((x) =>
        `<li><a href="/dat/${x.id}">Lượt đặt ${x.id}</a></li>`).join('')}</ul>`);
  });
}

module.exports = { tao };
if (require.main === module) {
  const cong = Number(process.env.PORT || 3000);
  tao().listen(cong, () => console.log(`http://localhost:${cong}`));
}
