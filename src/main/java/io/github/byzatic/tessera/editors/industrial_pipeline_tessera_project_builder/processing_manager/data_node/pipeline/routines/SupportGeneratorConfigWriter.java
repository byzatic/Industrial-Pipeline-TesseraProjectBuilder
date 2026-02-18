package io.github.byzatic.tessera.editors.industrial_pipeline_tessera_project_builder.processing_manager.data_node.pipeline.routines;
import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import com.google.gson.JsonArray;
import com.google.gson.JsonObject;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;

public class SupportGeneratorConfigWriter {

    private static final Gson GSON = new GsonBuilder()
            .setPrettyPrinting()
            .create();

    public static void createConfig(
            Path path,
            String generatorName,
            String specialValueRange
    ) throws IOException {

        if (generatorName == null || generatorName.isBlank()) {
            throw new IllegalArgumentException("generatorName must not be null or empty");
        }

        JsonObject root = new JsonObject();
        root.addProperty("generator_name", generatorName);
        root.addProperty(
                "special_value_range",
                specialValueRange == null ? "None" : specialValueRange
        );

        root.add("nominals", new JsonArray());

        if (path.getParent() != null) {
            Files.createDirectories(path.getParent());
        }

        Files.writeString(
                path,
                GSON.toJson(root),
                StandardCharsets.UTF_8
        );
    }
}
