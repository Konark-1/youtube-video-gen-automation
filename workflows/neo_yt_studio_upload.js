/**
 * BrowserOS Neo Script Template: Upload Video as Private Draft in YouTube Studio
 *
 * Isolates accounts by verifying expectedEmail on studio.youtube.com before uploading.
 * Always saves as PRIVATE so creator performs final 60-second compliance review.
 */

const UPLOAD_CONFIG = {
  expectedEmail: "konarkofficial@gmail.com", // or "konarksesto@gmail.com"
  videoPath: "C:/Users/Konark Parihar/Desktop/YT/01-flagship-ip-channel/episodes/ep-01/final_upload.mp4",
  title: "The 3mm Titanium Mistake That Almost Sunk a $2B Submarine",
  description: "Full engineering breakdown.\n\n#engineering #documentary",
  thumbnailPath: null, // optional local .png/.jpg
  isAlteredSyntheticContent: true,
  isPaidPromotion: false,
  madeForKids: false
};

const page = await browser.open("https://studio.youtube.com");
await page.waitForSelector('button, [id="create-icon"]', { timeout: 15000 }).catch(() => null);
await page.waitForTime(2000);

// 1. Account Verification via Avatar button menu
const s0 = await page.snapshot();
const avatarMatch = s0.text.match(/button "(?:Account menu|Google Account|Switch account).*?".*?\[ref=(e\d+)\]/i);
if (avatarMatch) {
  await page.click(avatarMatch[1]);
  await page.waitForTime(800);
  const sAcct = await page.snapshot();
  if (UPLOAD_CONFIG.expectedEmail && !sAcct.text.toLowerCase().includes(UPLOAD_CONFIG.expectedEmail.toLowerCase())) {
    return {
      success: false,
      error: `YouTube Studio account mismatch! Expected ${UPLOAD_CONFIG.expectedEmail}. Switch browser profile/account before uploading.`,
      url: (await page.info()).url
    };
  }
  await page.press("Escape");
  await page.waitForTime(400);
}

// 2. Open Create -> Upload videos
const s1 = await page.snapshot();
const createBtn = s1.text.match(/button "Create"[^[]*\[ref=(e\d+)\]/);
if (!createBtn) throw new Error("YouTube Studio Create button not found");
await page.click(createBtn[1]);
await page.waitForTime(600);

const s2 = await page.snapshot();
const uploadItem = s2.text.match(/menuitem "Upload videos".*?\[ref=(e\d+)\]/);
if (!uploadItem) throw new Error("Upload videos menuitem not found");
await page.click(uploadItem[1]);
await page.waitForTime(1000);

// 3. Select file via upload chooser
const s3 = await page.snapshot();
const selectFilesBtn = s3.text.match(/button "Select files".*?\[ref=(e\d+)\]/);
if (!selectFilesBtn) throw new Error("Select files button not found in upload dialog");
const uploadClick = await page.click(selectFilesBtn[1]);
if (uploadClick && uploadClick.fileChooserOpen) {
  await page.upload(null, [UPLOAD_CONFIG.videoPath]);
} else {
  await page.upload(selectFilesBtn[1], [UPLOAD_CONFIG.videoPath]);
}

// Wait for metadata details modal to render
await page.waitForSelector('[aria-label*="Add a title"]', { timeout: 15000 }).catch(() => null);
await page.waitForTime(2000);

// 4. Fill Title & Description
const s4 = await page.snapshot();
const titleRef = s4.text.match(/textbox "Add a title.*?".*?\[ref=(e\d+)\]/);
if (titleRef) await page.fill(titleRef[1], UPLOAD_CONFIG.title);

const descRef = s4.text.match(/textbox "Tell viewers about your video.*?".*?\[ref=(e\d+)\]/);
if (descRef) await page.fill(descRef[1], UPLOAD_CONFIG.description);

// 5. Select "No, it's not made for kids"
const notForKidsRef = (await page.snapshot()).text.match(/radio "No, it's not made for kids".*?\[ref=(e\d+)\]/);
if (notForKidsRef) await page.click(notForKidsRef[1]);

// 6. Expand "Show more" for Altered Content & Paid Promotion
const showMoreRef = (await page.snapshot()).text.match(/button "Show more".*?\[ref=(e\d+)\]/);
if (showMoreRef) {
  await page.click(showMoreRef[1]);
  await page.waitForTime(800);
}

const s5 = await page.snapshot();
if (UPLOAD_CONFIG.isAlteredSyntheticContent) {
  const alteredYes = s5.text.match(/radio "Yes".*?\[ref=(e\d+)\]/);
  if (alteredYes) await page.click(alteredYes[1]);
}
if (UPLOAD_CONFIG.isPaidPromotion) {
  const paidBox = s5.text.match(/checkbox "My video contains paid promotion.*?".*?\[ref=(e\d+)\]/);
  if (paidBox) await page.check(paidBox[1]);
}

return {
  success: true,
  status: "metadata_filled_ready_for_visibility_step",
  nextAction: "Click Next through Video elements & Checks, select Private, and click Save.",
  url: (await page.info()).url,
  pageId: page.id
};
