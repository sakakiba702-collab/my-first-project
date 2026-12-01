/**
 * SP_YouTube動画管理シート 自動収集スクリプト（Google Apps Script）
 *
 * 毎週、YouTube Data API v3 から
 *   1. キーワード検索で直近N日に伸びた動画
 *   2. 競合チャンネル一覧に登録済みチャンネルの直近の投稿
 * を集め、「動画データ」「競合チャンネル一覧」に追記・更新する。
 *
 * 初回セットアップ:
 *   1. スクリプトプロパティに YT_API_KEY を登録
 *   2. setupWeeklyTrigger を1回実行（毎週月曜6時に collect が動く）
 *   3. 動作確認したいときは collect を手動実行
 */

// ===== 設定 =====
const CONFIG = {
  days: 30,                 // 何日前までに公開された動画を対象にするか
  minViews: 10000,          // 動画データに追加する最低再生数
  maxChannelsToScan: 120,   // 登録済みチャンネルの巡回上限（クォータ対策）
  keywords: [
    '開運 BGM', '金運 周波数', '見るだけで 運気', '聴き流すだけ 金運', '浄化 BGM 528Hz',
    '引き寄せ 周波数', '宇宙銀行', '龍神 金運', '毘沙門天 金運', '恋愛成就 周波数',
    '邪気払い BGM', '一粒万倍日', '天赦日', '波動 高める 音楽', 'ソルフェジオ周波数',
  ],
};

const SHEET_VIDEOS = '動画データ';
const SHEET_CHANNELS = '競合チャンネル一覧';
const SHEET_LOG = 'データ取得元';

// 動画データの列（1始まり）。K,L,M,P,Q は ARRAYFORMULA なので書き込まない。
const V = { id: 1, title: 2, chName: 3, chId: 4, published: 5, duration: 6, views: 7, likes: 8, comments: 9, fetched: 10, thumbText: 14, thumbLayout: 15, keywords: 18 };
// 競合チャンネル一覧の列。J〜O は ARRAYFORMULA なので書き込まない。
const C = { name: 1, id: 2, handle: 3, genre: 4, opened: 5, subs: 6, views: 7, videos: 8, fetched: 9, keywords: 16, memo: 17 };

let quotaUsed = 0;

// ===== エントリポイント =====
function collect() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const now = new Date();
  const after = new Date(now.getTime() - CONFIG.days * 86400000).toISOString();

  // 1. キーワード検索
  const found = {}; // videoId -> Set(keyword)
  CONFIG.keywords.forEach(function (kw) {
    const r = api_('search', 100, {
      part: 'id', q: kw, type: 'video', order: 'viewCount', maxResults: 50,
      publishedAfter: after, regionCode: 'JP', relevanceLanguage: 'ja',
    });
    (r.items || []).forEach(function (it) { addFound_(found, it.id.videoId, kw); });
  });

  // 2. 登録済みチャンネルの直近投稿
  const chSheet = ss.getSheetByName(SHEET_CHANNELS);
  const chRows = readRows_(chSheet);
  const knownChannelIds = chRows.map(function (r) { return String(r[C.id - 1]); }).filter(String);
  knownChannelIds.slice(0, CONFIG.maxChannelsToScan).forEach(function (cid) {
    const uploads = 'UU' + cid.slice(2);
    const r = api_('playlistItems', 1, { part: 'contentDetails', playlistId: uploads, maxResults: 20 }, true);
    if (!r) return;
    (r.items || []).forEach(function (it) {
      if (it.contentDetails.videoPublishedAt && it.contentDetails.videoPublishedAt >= after) {
        addFound_(found, it.contentDetails.videoId, 'チャンネル巡回');
      }
    });
  });

  // 3. 動画の詳細
  const videos = [];
  chunk_(Object.keys(found), 50).forEach(function (ids) {
    const r = api_('videos', 1, { part: 'snippet,statistics,contentDetails', id: ids.join(','), maxResults: 50 });
    (r.items || []).forEach(function (v) {
      const s = v.snippet, st = v.statistics || {};
      videos.push({
        id: v.id, title: s.title, chId: s.channelId, chName: s.channelTitle,
        published: new Date(s.publishedAt), duration: isoDur_(v.contentDetails.duration),
        views: Number(st.viewCount || 0), likes: Number(st.likeCount || 0), comments: Number(st.commentCount || 0),
        keywords: Array.from(found[v.id]).join(' / '),
      });
    });
  });

  // 4. チャンネル情報（日本語チャンネルだけ残す）
  const chInfo = {};
  chunk_(Array.from(new Set(videos.map(function (v) { return v.chId; }))), 50).forEach(function (ids) {
    const r = api_('channels', 1, { part: 'snippet,statistics', id: ids.join(','), maxResults: 50 });
    (r.items || []).forEach(function (c) { chInfo[c.id] = c; });
  });
  const isJapanese = function (cid) {
    const c = chInfo[cid];
    return c && /[぀-ヿ]/.test(c.snippet.title + (c.snippet.description || ''));
  };

  // 5. 動画データへ反映（既存は数値を更新、新規はしきい値以上を追記）
  const vSheet = ss.getSheetByName(SHEET_VIDEOS);
  const vRows = readRows_(vSheet);
  const vIndex = {};
  vRows.forEach(function (r, i) { if (r[V.id - 1]) vIndex[String(r[V.id - 1])] = i + 2; });
  let vAdded = 0, vUpdated = 0;
  const targets = videos.filter(function (v) { return isJapanese(v.chId); });
  targets.forEach(function (v) {
    const row = vIndex[v.id];
    if (row) {
      vSheet.getRange(row, V.views, 1, 4).setValues([[v.views, v.likes, v.comments, now]]);
      vUpdated++;
    }
  });
  const newVideos = targets.filter(function (v) { return !vIndex[v.id] && v.views >= CONFIG.minViews; })
    .sort(function (a, b) { return b.views - a.views; });
  if (newVideos.length) {
    const start = lastDataRow_(vSheet, V.id) + 1;
    vSheet.getRange(start, 1, newVideos.length, 10).setValues(newVideos.map(function (v) {
      return ["'" + v.id, v.title, v.chName, "'" + v.chId, v.published, v.duration, v.views, v.likes, v.comments, now];
    }));
    vSheet.getRange(start, V.keywords, newVideos.length, 1).setValues(newVideos.map(function (v) { return [v.keywords]; }));
    vAdded = newVideos.length;
  }

  // 6. 競合チャンネル一覧へ反映
  const cIndex = {};
  chRows.forEach(function (r, i) { if (r[C.id - 1]) cIndex[String(r[C.id - 1])] = i + 2; });
  const newChannelIds = Array.from(new Set(newVideos.map(function (v) { return v.chId; })));
  const allChIds = Array.from(new Set(knownChannelIds.concat(newChannelIds)));
  // 既存チャンネルのうち今回情報を取れていないものも統計を更新
  const missing = allChIds.filter(function (id) { return !chInfo[id]; });
  chunk_(missing, 50).forEach(function (ids) {
    const r = api_('channels', 1, { part: 'snippet,statistics', id: ids.join(','), maxResults: 50 });
    (r.items || []).forEach(function (c) { chInfo[c.id] = c; });
  });
  let cAdded = 0, cUpdated = 0;
  const appendCh = [];
  allChIds.forEach(function (cid) {
    const c = chInfo[cid];
    if (!c) return;
    const st = c.statistics || {};
    const row = cIndex[cid];
    if (row) {
      chSheet.getRange(row, C.subs, 1, 4).setValues([[Number(st.subscriberCount || 0), Number(st.viewCount || 0), Number(st.videoCount || 0), now]]);
      cUpdated++;
    } else {
      const kws = Array.from(new Set(newVideos.filter(function (v) { return v.chId === cid; })
        .map(function (v) { return v.keywords; }).join(' / ').split(' / '))).join(' / ');
      appendCh.push([c.snippet.title, "'" + cid, c.snippet.customUrl || '', genre_(c), new Date(c.snippet.publishedAt),
        Number(st.subscriberCount || 0), Number(st.viewCount || 0), Number(st.videoCount || 0), now, kws]);
    }
  });
  if (appendCh.length) {
    const start = lastDataRow_(chSheet, C.id) + 1;
    chSheet.getRange(start, 1, appendCh.length, 9).setValues(appendCh.map(function (r) { return r.slice(0, 9); }));
    chSheet.getRange(start, C.keywords, appendCh.length, 1).setValues(appendCh.map(function (r) { return [r[9]]; }));
    cAdded = appendCh.length;
  }

  // 7. 取得記録
  const tz = 'Asia/Tokyo';
  ss.getSheetByName(SHEET_LOG).appendRow([
    '動画データ / 競合チャンネル一覧', 'YouTube Data API v3', 'search / playlistItems / videos / channels',
    'Apps Script（自動・週次）', 'キーワード' + CONFIG.keywords.length + '個の検索と登録チャンネルの巡回',
    'days=' + CONFIG.days + ', minViews=' + CONFIG.minViews,
    Utilities.formatDate(now, tz, 'yyyy-MM-dd HH:mm') + ' JST', '自動実行',
    '動画 追加' + vAdded + ' / 更新' + vUpdated + '、チャンネル 追加' + cAdded + ' / 更新' + cUpdated,
    '日本語チャンネルのみ。新規動画は再生数' + CONFIG.minViews + '以上', '使用クォータ約' + quotaUsed + 'ユニット',
  ]);
}

/** 毎週月曜6時に collect を実行するトリガーを作る（1回だけ実行） */
function setupWeeklyTrigger() {
  ScriptApp.getProjectTriggers().forEach(function (t) {
    if (t.getHandlerFunction() === 'collect') ScriptApp.deleteTrigger(t);
  });
  ScriptApp.newTrigger('collect').timeBased().onWeekDay(ScriptApp.WeekDay.MONDAY).atHour(6).inTimezone('Asia/Tokyo').create();
}

// ===== ヘルパー =====
function api_(endpoint, cost, params, allowNotFound) {
  const key = PropertiesService.getScriptProperties().getProperty('YT_API_KEY');
  if (!key) throw new Error('スクリプトプロパティ YT_API_KEY が未設定です');
  const qs = Object.keys(params).map(function (k) { return k + '=' + encodeURIComponent(params[k]); }).join('&');
  const res = UrlFetchApp.fetch('https://www.googleapis.com/youtube/v3/' + endpoint + '?' + qs + '&key=' + key, { muteHttpExceptions: true });
  quotaUsed += cost;
  const code = res.getResponseCode();
  if (code === 404 && allowNotFound) return null;
  if (code !== 200) throw new Error('YouTube API ' + endpoint + ' ' + code + ': ' + res.getContentText().slice(0, 300));
  return JSON.parse(res.getContentText());
}

function addFound_(found, id, kw) { (found[id] = found[id] || new Set()).add(kw); }

function chunk_(arr, n) {
  const out = [];
  for (let i = 0; i < arr.length; i += n) out.push(arr.slice(i, i + n));
  return out;
}

function isoDur_(s) {
  const m = /P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?/.exec(s || '');
  if (!m) return 0;
  return (+m[1] || 0) * 86400 + (+m[2] || 0) * 3600 + (+m[3] || 0) * 60 + (+m[4] || 0);
}

function readRows_(sheet) {
  const last = sheet.getLastRow();
  if (last < 2) return [];
  return sheet.getRange(2, 1, last - 1, sheet.getLastColumn()).getValues();
}

/** 指定列で値が入っている最後の行（ARRAYFORMULA列に引っ張られないように列単位で判定） */
function lastDataRow_(sheet, col) {
  const vals = sheet.getRange(1, col, sheet.getMaxRows(), 1).getValues();
  for (let i = vals.length - 1; i >= 0; i--) if (vals[i][0] !== '') return i + 1;
  return 1;
}

function genre_(c) {
  const s = c.snippet.title + ' ' + (c.snippet.description || '').slice(0, 400);
  const rules = [
    ['占い・霊視', /タロット|鑑定|占い|霊視|霊能|霊媒|干支/],
    ['暦・開運日', /暦|こよみ|日めくり|吉日/],
    ['神仏・真言', /住職|ブッダ|神宮|神社|龍神|仏|真言|お寺/],
    ['ヒーリングBGM・周波数', /BGM|Hz|周波数|Healing|healing|Music|音楽|Sound|睡眠|瞑想|ヒーリング/],
    ['引き寄せ・宇宙', /宇宙|引き寄せ|バシャール|プレアデス|潜在意識|波動/],
  ];
  for (let i = 0; i < rules.length; i++) if (rules[i][1].test(s)) return rules[i][0];
  return 'その他';
}
