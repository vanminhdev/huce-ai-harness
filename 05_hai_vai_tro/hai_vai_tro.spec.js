const { test, expect } = require('@playwright/test');

async function dangNhap(browser, ten, mk) {
  const nguCanh = await browser.newContext();   // cookie tách biệt
  const trang = await nguCanh.newPage();
  await trang.goto('/');
  await trang.getByLabel('Tên').fill(ten);
  await trang.getByLabel('Mật khẩu').fill(mk);
  await trang.getByRole('button', { name: 'Đăng nhập' }).click();
  return trang;
}

test('khách đặt sân, quản trị viên xác nhận', async ({ browser }) => {
  const khach = await dangNhap(browser, 'khach_a', 'thu-a');
  const quanTri = await dangNhap(browser, 'quan_tri', 'thu-qt');

  await khach.getByRole('button', { name: 'Gửi yêu cầu' }).click();
  await expect(khach.getByRole('status')).toHaveText('Chờ xác nhận');

  await quanTri.goto(khach.url());
  await quanTri.getByRole('button', { name: 'Xác nhận' }).click();
  await expect(quanTri.getByRole('status')).toHaveText('Đã xác nhận');

  await khach.reload();
  await expect(khach.getByRole('status')).toHaveText('Đã xác nhận');
});

test('khách B không xem được lượt đặt của khách A', async ({ browser }) => {
  const a = await dangNhap(browser, 'khach_a', 'thu-a');
  const b = await dangNhap(browser, 'khach_b', 'thu-b');
  await a.getByRole('button', { name: 'Gửi yêu cầu' }).click();
  await expect(a.getByRole('status')).toBeVisible();
  const traLoi = await b.goto(a.url());
  expect(traLoi.status()).toBe(404);
});
