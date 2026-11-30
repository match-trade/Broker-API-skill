/*
 * Broker API v2 — Java snippets: REST (java.net.http) + gRPC streaming.
 * Creds from env: MTR_BASE, MTR_TOKEN, MTR_GRPC_HOST. Never hard-code real tokens.
 *
 * gRPC stubs: generate from assets/broker_api_v2.proto into package
 *   com.matchtrade.mtr.broker_api.grpc  (java_multiple_files = true)
 * e.g. protobuf-maven-plugin with protoc-gen-grpc-java, or:
 *   protoc -I assets --java_out=gen --grpc-java_out=gen assets/broker_api_v2.proto
 */
import java.net.URI;
import java.net.http.*;
import java.time.Duration;

import io.grpc.*;
import io.grpc.stub.MetadataUtils;
import com.matchtrade.mtr.broker_api.grpc.*;   // generated

public class grpc_client {

  // ---------- REST ----------
  static HttpResponse<String> rest(String method, String path, String jsonBody) throws Exception {
    String base  = System.getenv().getOrDefault("MTR_BASE", "https://broker-api-v2-mtruat.match-trade.com");
    String token = System.getenv("MTR_TOKEN");
    HttpRequest.BodyPublisher pub = (jsonBody == null)
        ? HttpRequest.BodyPublishers.noBody()
        : HttpRequest.BodyPublishers.ofString(jsonBody);
    HttpRequest req = HttpRequest.newBuilder(URI.create(base + path))
        .timeout(Duration.ofSeconds(30))
        .header("Authorization", "Bearer " + token)
        .header("Content-Type", "application/json")
        .method(method, pub)
        .build();
    HttpResponse<String> res = HttpClient.newHttpClient()
        .send(req, HttpResponse.BodyHandlers.ofString());
    if (res.statusCode() >= 400)        // body = {status,title,detail,path,timestamp}
      throw new RuntimeException("HTTP " + res.statusCode() + ": " + res.body());
    return res;                          // 204 -> empty body (some updates)
  }

  // ---------- gRPC: consume the equity stream ----------
  static void equityStream() {
    String host  = System.getenv().getOrDefault("MTR_GRPC_HOST", "grpc-broker-api-v2-mtruat.match-trade.com");
    String token = System.getenv("MTR_TOKEN");

    ManagedChannel channel = ManagedChannelBuilder
        .forAddress(host, 8083)
        .useTransportSecurity()          // TLS on public hosts
        .build();

    Metadata md = new Metadata();
    md.put(Metadata.Key.of("authorization", Metadata.ASCII_STRING_MARSHALLER), "Bearer " + token);

    EquityServiceExternalGrpc.EquityServiceExternalBlockingStub stub =
        EquityServiceExternalGrpc.newBlockingStub(channel)
            .withInterceptors(MetadataUtils.newAttachHeadersInterceptor(md));

    PBEquityRequestExternal req = PBEquityRequestExternal.newBuilder()
        // .addLogins("149937").addGroups("testUSD")   // filter server-side
        .build();

    java.util.Iterator<PBEquityStreamResponseExternal> it = stub.getEquityStream(req);
    while (it.hasNext()) {
      PBEquityStreamResponseExternal msg = it.next();
      // Each stream also emits `heartbeat = true` ~every 30s when idle — treat as liveness.
      System.out.println(msg);
    }
    // On stream end/error: reconnect with backoff and re-send the request.
  }

  public static void main(String[] args) throws Exception {
    System.out.println(rest("GET", "/v1/group-names", null).body());
  }
}
