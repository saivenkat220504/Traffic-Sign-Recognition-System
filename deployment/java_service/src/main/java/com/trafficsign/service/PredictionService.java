package com.trafficsign.service;

import com.trafficsign.model.PredictionResponse;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.core.io.ByteArrayResource;
import org.springframework.http.*;
import org.springframework.stereotype.Service;
import org.springframework.util.LinkedMultiValueMap;
import org.springframework.util.MultiValueMap;
import org.springframework.web.client.RestTemplate;
import org.springframework.web.multipart.MultipartFile;

@Service
public class PredictionService {

    @Value("${model.service.url:http://localhost:8080}")
    private String modelServiceUrl;

    private final RestTemplate restTemplate = new RestTemplate();

    public PredictionResponse predict(MultipartFile file) throws Exception {
        HttpHeaders headers = new HttpHeaders();
        headers.setContentType(MediaType.MULTIPART_FORM_DATA);

        MultiValueMap<String, Object> body = new LinkedMultiValueMap<>();
        ByteArrayResource resource = new ByteArrayResource(file.getBytes()) {
            @Override public String getFilename() { return file.getOriginalFilename(); }
        };
        body.add("image", resource);

        HttpEntity<MultiValueMap<String, Object>> entity = new HttpEntity<>(body, headers);
        ResponseEntity<PredictionResponse> response = restTemplate.exchange(
            modelServiceUrl + "/predict", HttpMethod.POST, entity, PredictionResponse.class);
        return response.getBody();
    }

    public String healthCheck() {
        return restTemplate.getForObject(modelServiceUrl + "/health", String.class);
    }
}
