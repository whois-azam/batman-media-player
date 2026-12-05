package com.batman.player.web;

import android.net.Uri;
import android.webkit.WebResourceResponse;

import java.io.ByteArrayInputStream;
import java.util.Arrays;
import java.util.HashSet;
import java.util.Locale;
import java.util.Set;

/**
 * Lightweight domain and URL filter for blocking mobile ad networks, popunders, and trackers.
 */
public class BatmanAdBlocker {

    private static final Set<String> AD_DOMAINS = new HashSet<>(Arrays.asList(
        "doubleclick.net",
        "googlesyndication.com",
        "googleadservices.com",
        "adservice.google.com",
        "pagead2.googlesyndication.com",
        "adnxs.com",
        "adsrvr.org",
        "adform.net",
        "adroll.com",
        "advertising.com",
        "amazon-adsystem.com",
        "taboola.com",
        "outbrain.com",
        "mgid.com",
        "revcontent.com",
        "criteo.com",
        "criteo.net",
        "rubiconproject.com",
        "pubmatic.com",
        "openx.net",
        "casalemedia.com",
        "smartadserver.com",
        "bidswitch.net",
        "sharethrough.com",
        "33across.com",
        "media.net",
        "zedo.com",
        "adsterra.com",
        "adsterratools.com",
        "effectivegatecpm.com",
        "highperformanceformat.com",
        "topcreativeformat.com",
        "popads.net",
        "popcash.net",
        "propellerads.com",
        "propellerclick.com",
        "clickadu.com",
        "exoclick.com",
        "exosrv.com",
        "juicyads.com",
        "trafficjunky.net",
        "trafficfactory.biz",
        "hilltopads.net",
        "monetag.com",
        "onclkds.com",
        "acscdn.com",
        "a-ads.com",
        "bidvertiser.com",
        "adcolony.com",
        "applovin.com",
        "unityads.unity3d.com",
        "vungle.com",
        "inmobi.com",
        "chartboost.com",
        "scorecardresearch.com",
        "quantserve.com",
        "moatads.com",
        "doubleverify.com"
    ));

    private static final String[] AD_HOST_KEYWORDS = {
        "adserver", "popads", "popcash", "adsterra", "propeller",
        "clickadu", "exoclick", "juicyads", "trafficjunky", "hilltopads",
        "monetag", "onclkds", "bidvertiser"
    };

    private int mBlockedCount = 0;

    public boolean isAdRequest(String url, String currentPageHost) {
        if (url == null || url.isEmpty()) return false;
        String lower = url.toLowerCase(Locale.ROOT);
        if (!lower.startsWith("http://") && !lower.startsWith("https://")) {
            return false;
        }

        Uri uri = Uri.parse(lower);
        String host = uri.getHost();
        if (host == null || host.isEmpty()) return false;

        // Exact domain or subdomain match against known ad networks
        for (String domain : AD_DOMAINS) {
            if (host.equals(domain) || host.endsWith("." + domain)) {
                return true;
            }
        }

        // Common ad host keywords
        for (String kw : AD_HOST_KEYWORDS) {
            if (host.contains(kw)) {
                return true;
            }
        }

        // Subdomain ad prefixes on external hosts (e.g. ads.example.com)
        if ((host.startsWith("ads.") || host.startsWith("ad.") || host.startsWith("adserver.") ||
             host.startsWith("pop.") || host.startsWith("track.")) &&
            (currentPageHost == null || !host.equals(currentPageHost))) {
            return true;
        }

        // Path-level checks for Google / third-party ad delivery endpoints
        String path = uri.getPath();
        if (path != null) {
            if (path.contains("/pagead/") || path.contains("/popunder") || path.contains("/adbanner")) {
                return true;
            }
        }

        return false;
    }

    public WebResourceResponse createEmptyResponse() {
        mBlockedCount++;
        return new WebResourceResponse("text/plain", "utf-8", new ByteArrayInputStream(new byte[0]));
    }

    public int getBlockedCount() {
        return mBlockedCount;
    }

    public void resetBlockedCount() {
        mBlockedCount = 0;
    }
}
